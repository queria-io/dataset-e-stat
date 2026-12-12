import csv
import io
import unittest
from datetime import date

from pipelines.traffic_accident import (
    DOWNLOAD_URL,
    HEADER,
    HOKKAIDO_DISTRICTS,
    MEASURES,
    PREFECTURE_NAMES,
    TABLE_NAME,
    parse_csv,
    select_files,
)

JANUARY = date(2021, 1, 1)
FILE_ID = "000032053257"


def monthly_rows():
    def row(code, bureau, name, accidents):
        return [code, bureau, name, str(accidents), "", "", "0", "", "", "", str(accidents), "", ""]

    return [
        [f"表4-1　{TABLE_NAME}", *([""] * 10), "(令和3年1月中)", ""],
        [""] * 13,
        ["", "", "", *MEASURES],
        HEADER,
        *(row("", "北海道", name, 1) for name in sorted(HOKKAIDO_DISTRICTS)),
        row("01", "北海道", "計", 5),
        *(row(str(code), "", name, 1) for code, name in enumerate(PREFECTURE_NAMES[1:], 2)),
        row("00", "全国", "", 51),
        ["注　増減数（率）は、前年同期と比較した値である。", *([""] * 12)],
    ]


def parse(rows, encoding="cp932", month=JANUARY, file_id=FILE_ID):
    buf = io.StringIO()
    csv.writer(buf).writerows(rows)
    return parse_csv(buf.getvalue().encode(encoding), month, file_id, "test-sha")


def catalog_item(*versions):
    return {
        "DATASET": {"TITLE": {
            "TABULATION_CATEGORY": "交通事故統計月報", "CYCLE": "月次", "SURVEY_DATE": 202101,
        }},
        "RESOURCES": {"RESOURCE": [
            {
                "TITLE": {"TABLE_NO": "4-1", "TABLE_NAME": TABLE_NAME},
                "FORMAT": "CSV",
                "URL": DOWNLOAD_URL + file_id,
                "RELEASE_DATE": released,
                "LAST_MODIFIED_DATE": modified,
            }
            for file_id, released, modified in versions
        ]},
    }


class TrafficAccidentTest(unittest.TestCase):
    def test_encodings_and_source_codes(self):
        for encoding in ("cp932", "utf-8", "utf-8-sig"):
            with self.subTest(encoding=encoding):
                rows = parse(monthly_rows(), encoding)
                self.assertEqual(len(rows), 48)
                self.assertEqual(rows[1]["source_prefecture_name"], "北海道")
                self.assertEqual(rows[1]["accident_count_provisional"], 5)
                self.assertEqual(rows[2]["source_region_code"], "2")
                self.assertEqual(rows[2]["prefecture_code"], "02")

    def test_only_known_source_code_mismatches_are_normalized(self):
        rows = monthly_rows()
        rows[0][11] = "(令和4年6月中)"
        next(row for row in rows if row[2] == "岩手")[0] = "4"
        next(row for row in rows if row[2] == "宮城")[0] = "7"
        month = date(2022, 6, 1)
        repaired = parse(rows, month=month, file_id="000032220940")
        self.assertEqual([(row["prefecture_code"], row["source_region_code"]) for row in repaired[3:5]],
                         [("03", "4"), ("04", "7")])
        with self.assertRaisesRegex(ValueError, "コードまたは名称が不正"):
            parse(rows, month=month, file_id=FILE_ID)

    def test_validation_stops_on_bad_rows(self):
        rows = monthly_rows()
        with self.assertRaisesRegex(ValueError, "調査月"):
            parse(rows, month=date(2021, 2, 1))
        with self.assertRaisesRegex(ValueError, "重複"):
            parse([*rows, rows[-2]])
        with self.assertRaisesRegex(ValueError, "不足している地域コード"):
            parse(rows[:10] + rows[11:])
        rows[-4][3] = ""
        with self.assertRaisesRegex(ValueError, "件数・人数が欠損"):
            parse(rows)

    def test_validates_hokkaido_and_national_totals(self):
        rows = monthly_rows()
        rows[-2][3] = "52"
        with self.assertRaisesRegex(ValueError, "全国行と一致しない"):
            parse(rows)
        rows[4][3] = "2"
        with self.assertRaisesRegex(ValueError, "道計と不一致"):
            parse(rows)

    def test_revision_uses_dates_and_ignores_repeated_catalog_entries(self):
        corrected = "000000000001"
        old = (FILE_ID, "2021-02-20", "2021-02-20")
        new = (corrected, "2021-02-19", "2021-02-21")
        self.assertEqual(select_files([catalog_item(new, old, new)], date(2021, 3, 1)), {JANUARY: corrected})
        with self.assertRaisesRegex(ValueError, "同じ公開・更新日"):
            select_files([catalog_item(old, (corrected, *old[1:]))], date(2021, 3, 1))

    def test_missing_month_and_stale_catalog_stop_the_build(self):
        item = catalog_item((FILE_ID, "2021-03-19", "2021-03-19"))
        item["DATASET"]["TITLE"]["SURVEY_DATE"] = 202102
        with self.assertRaisesRegex(ValueError, "見つからない調査月: 2021-01"):
            select_files([item], date(2021, 3, 1))
        with self.assertRaisesRegex(ValueError, "想定外の範囲"):
            select_files([item], date(2021, 6, 1))
