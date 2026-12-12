import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import traceback
import unittest
from datetime import date
from http.client import IncompleteRead
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from pipelines.traffic_accident import (
    DOWNLOAD_URL,
    HEADER,
    HOKKAIDO_DISTRICTS,
    MEASURES,
    PREFECTURE_NAMES,
    TABLE_NAME,
    VERIFIED_THROUGH,
    build_traffic_accident,
    catalog_pages,
    expected_months,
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
        january = catalog_item((FILE_ID, "2021-02-19", "2021-02-19"))
        item["RESOURCES"]["RESOURCE"][0]["URL"] = DOWNLOAD_URL + "000000000002"
        with self.assertRaisesRegex(ValueError, "想定外の範囲"):
            select_files([january, item], date(2021, 6, 1))


    def test_accepts_march_before_january_publication(self):
        items = catalog_covering(date(2023, 11, 1))
        self.assertEqual(max(select_files(items, date(2024, 3, 5))), date(2023, 11, 1))
        with self.assertRaisesRegex(ValueError, "想定外の範囲"):
            select_files(items, date(2024, 4, 1))

    def test_rejects_missing_verified_or_previously_published_month(self):
        through_september = catalog_covering(date(2026, 9, 1))
        with self.assertRaisesRegex(ValueError, "調査月: 2026-10.*復旧"):
            select_files(through_september, date(2026, 12, 12),
                         required_months=expected_months(VERIFIED_THROUGH))

        through_october = catalog_covering(VERIFIED_THROUGH)
        november = date(2026, 11, 1)
        with self.assertRaisesRegex(ValueError, "調査月: 2026-11"):
            select_files(through_october, date(2026, 12, 12), required_months={november})
        self.assertIn(november, select_files(catalog_covering(november), date(2026, 12, 12),
                                             required_months={november}))

    def test_build_reads_previous_months_without_local_parquet(self):
        con = Mock()
        con.execute.return_value.fetchall.return_value = [(date(2026, 11, 1),)]
        with (
            TemporaryDirectory() as tmp,
            patch("pipelines.traffic_accident.source_file.previous_catalog") as catalog,
            patch("pipelines.traffic_accident.source_file.previous_table_exists", return_value=True),
            patch("pipelines.traffic_accident.catalog_pages", return_value=catalog_covering(VERIFIED_THROUGH)),
            patch("pipelines.traffic_accident.source_file.fetch") as fetch,
        ):
            catalog.return_value.__enter__.return_value = con
            dest = Path(tmp) / "traffic_accident"
            with self.assertRaisesRegex(ValueError, "調査月: 2026-11"):
                build_traffic_accident(str(dest), "fixture")
            self.assertFalse(dest.exists())
            fetch.assert_not_called()
            con.execute.assert_called_once_with(
                "SELECT DISTINCT month FROM previous.traffic_accident.accidents_by_prefecture_monthly"
            )

    def test_skips_unrelated_items_and_accepts_single_resource(self):
        older = catalog_item((FILE_ID, "2021-02-19", "2021-02-19"))
        older["DATASET"]["TITLE"]["SURVEY_DATE"] = 202011
        item = catalog_item((FILE_ID, "2021-02-19", "2021-02-19"))
        item["RESOURCES"]["RESOURCE"].insert(0, {"TITLE": {"TABLE_NAME": "参考資料"}})
        self.assertEqual(select_files([{}, older, item], date(2021, 3, 1)), {JANUARY: FILE_ID})
        item["RESOURCES"]["RESOURCE"] = item["RESOURCES"]["RESOURCE"][-1]
        self.assertEqual(select_files([item], date(2021, 3, 1)), {JANUARY: FILE_ID})

    def test_rejects_invalid_urls_and_an_id_shared_by_different_months(self):
        for url in (DOWNLOAD_URL + "1", DOWNLOAD_URL.replace("fileKind=1","fileKind=4") + FILE_ID,
                    DOWNLOAD_URL.replace("www.e-stat.go.jp","www.example.com") + FILE_ID):
            with self.subTest(url=url):
                item = catalog_item((FILE_ID, "2021-02-19", "2021-02-19"))
                item["RESOURCES"]["RESOURCE"][0]["URL"] = url
                with self.assertRaisesRegex(ValueError, "URL が不正"):
                    select_files([item], date(2021, 3, 1))
        jan, feb = [catalog_item((FILE_ID, "2021-02-19", "2021-02-19")) for _ in range(2)]
        feb["DATASET"]["TITLE"]["SURVEY_DATE"] = 202102
        with self.assertRaisesRegex(ValueError, "同一ファイル ID が複数月"):
            select_files([jan, feb], date(2021, 3, 1))

    def test_rejects_measure_header_or_row_shape_changes(self):
        rows = monthly_rows()
        rows[2][3] = "交通事故件数（確定値）"
        with self.assertRaisesRegex(ValueError, "速報／確定区分"):
            parse(rows)
        rows = monthly_rows()
        rows[9] = rows[9][:-1]
        with self.assertRaisesRegex(ValueError, "列数が一致しない"):
            parse(rows)

    def test_catalog_retries_and_paginates(self):
        def response(item, next_key=None):
            return io.BytesIO(json.dumps({"GET_DATA_CATALOG": {
                "RESULT": {"STATUS": 0},
                "DATA_CATALOG_LIST_INF": {
                    "DATA_CATALOG_INF": item,
                    "RESULT_INF": {"NEXT_KEY": next_key},
                },
            }}).encode())

        secret = "fixture-secret"
        with patch("pipelines.traffic_accident.urlopen", side_effect=[
            IncompleteRead(b""), response({"page": 1}, 2), response([{"page": 2}]),
        ]) as urlopen, patch("pipelines.traffic_accident.time.sleep") as sleep:
            with self.assertLogs("pipelines", level="WARNING") as logs:
                self.assertEqual(list(catalog_pages(secret)), [{"page": 1}, {"page": 2}])
            self.assertNotIn(secret, str(logs.output))
            sleep.assert_called_once_with(1)
            requests = [call.args[0] for call in urlopen.call_args_list]
            self.assertEqual([parse_qs(urlsplit(request.full_url).query)["startPosition"]
                              for request in requests], [["1"], ["1"], ["2"]])
            self.assertEqual(requests[0].get_header("User-agent"), "dataset-e-stat")

        with patch("pipelines.traffic_accident.urlopen", return_value=response({"page": 1}, 1)):
            with self.assertRaisesRegex(RuntimeError, "NEXT_KEY"):
                list(catalog_pages(secret))
        with patch("pipelines.traffic_accident.urlopen", return_value=response({"page": 1}, secret)):
            with self.assertRaisesRegex(RuntimeError, "NEXT_KEY が不正") as error:
                list(catalog_pages(secret))
            self.assertNotIn(secret, "".join(traceback.format_exception(error.exception)))

    def test_empty_api_result_reports_required_months(self):
        empty_response = io.BytesIO(b'{"GET_DATA_CATALOG":{"RESULT":{"STATUS":1}}}')
        with patch("pipelines.traffic_accident.urlopen", return_value=empty_response):
            with self.assertRaisesRegex(ValueError, "調査月: 2021-01"):
                select_files(catalog_pages("fixture"), date(2026, 12, 12), required_months={JANUARY})

    def test_catalog_errors_do_not_expose_key(self):
        secret = "fixture-secret"
        def failing_request(request, **kwargs):
            raise HTTPError(request.full_url, code, f"upstream {secret}", None, None)

        for code, attempts in ((503, 5), (429, 5), (403, 1)):
            with self.subTest(code=code), patch("pipelines.traffic_accident.urlopen",
                 side_effect=failing_request) as urlopen, patch("pipelines.traffic_accident.time.sleep"):
                with self.assertRaises(RuntimeError) as error:
                    list(catalog_pages(secret))
                self.assertEqual(urlopen.call_count, attempts)
                self.assertNotIn(secret, "".join(traceback.format_exception(error.exception)))


def catalog_covering(through):
    items = []
    for period in sorted(expected_months(through)):
        code = period.strftime("%Y%m")
        item = catalog_item((f"000000{code}", "2021-02-19", "2021-02-19"))
        item["DATASET"]["TITLE"]["SURVEY_DATE"] = int(code)
        items.append(item)
    return items
