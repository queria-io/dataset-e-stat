import hashlib
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import pyarrow.parquet as pq
from openpyxl import Workbook

from pipelines import foreign_residents as residents

JUNE = date(2024, 6, 30)
DECEMBER = date(2024, 12, 31)
HEADER = ("国籍・地域", "在留資格", "性別", "年齢", "都道府県", "在留外国人数")
PREFECTURES = [f"{i:02}：{i}県" for i in range(1, 48)] + ["48：未定・不詳"]


class ForeignResidentsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tables = [
            {"name": f"foreign_residents_{suffix}"}
            for suffix in ("prefecture", "source_file")
        ]

    def path(self, table):
        return self.root / f"{table['name']}.parquet"

    def workbook(self, period, *, bad_cell=None, duplicate=False, count=2):
        book = Workbook()
        book.active.title = "PVT"
        name = "令和６年６月末" if period == JUNE else "令和6年12月末"
        sheet = book.create_sheet(name)
        header = (
            HEADER
            if period == JUNE
            else (residents.AGE_GROUP_HEADER, *reversed(HEADER))
        )
        sheet.append(header)
        for region in PREFECTURES:
            row = dict(
                zip(
                    HEADER,
                    (
                        "01_012：（朝鮮）",
                        "39：特別永住者",
                        "3:その他",
                        "04歳",
                        region,
                        count,
                    ),
                )
            )
            row[residents.AGE_GROUP_HEADER] = "01_０～４歳"
            if bad_cell:
                field, value = bad_cell
                row[field] = value
            sheet.append([row[key] for key in header])
        if duplicate:
            sheet.append([row[key] for key in header])
        file = self.root / f"{period}.xlsx"
        book.save(file)
        return file

    def entry(self, file, infid, count=2):
        return {
            "stat_infid": infid,
            "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
            "rows": len(PREFECTURES),
            "total": len(PREFECTURES) * count,
        }

    def test_current_layouts(self):
        for period in (JUNE, DECEMBER):
            with self.subTest(period=period):
                file = self.workbook(period)
                table = residents.parse_t1(file, period, self.entry(file, "001"))
                unknown = table.to_pylist()[-1]
                self.assertEqual(unknown["prefecture_code"], "48")
                self.assertEqual(unknown["prefecture_name"], "未定・不詳")
                self.assertEqual(unknown["nationality_name"], "（朝鮮）")
                self.assertEqual(unknown["sex"], "その他")
                self.assertEqual(unknown["age"], 4)

    def test_unexpected_cells(self):
        for field, value in (
            ("国籍・地域", "01_012:朝鮮"),
            ("在留資格", "39:特別永住者"),
            ("性別", "3：その他"),
            ("性別", "4:その他"),
            ("都道府県", "49：未定・不詳"),
            ("都道府県", "48：沖縄県"),
            ("年齢", "不詳"),
            (residents.AGE_GROUP_HEADER, "02_５～９歳"),
            (residents.AGE_GROUP_HEADER, None),
            ("在留外国人数", None),
            ("在留外国人数", "X"),
            ("在留外国人数", 0.5),
        ):
            with self.subTest(field=field, value=value):
                file = self.workbook(DECEMBER, bad_cell=(field, value))
                with self.assertRaisesRegex(ValueError, "2 行目"):
                    residents.parse_t1(file, DECEMBER, self.entry(file, "002"))

    def test_duplicate_wrong_period_and_total(self):
        file = self.workbook(JUNE, duplicate=True)
        with self.assertRaisesRegex(ValueError, "重複"):
            residents.parse_t1(file, JUNE, self.entry(file, "001"))
        file = self.workbook(JUNE)
        with self.assertRaisesRegex(ValueError, "データシート"):
            residents.parse_t1(file, DECEMBER, self.entry(file, "001"))
        with self.assertRaisesRegex(ValueError, "人数照合"):
            residents.parse_t1(file, JUNE, self.entry(file, "001", count=3))

    def test_missing_half_year(self):
        for missing in (JUNE, DECEMBER):
            entries = {
                str(period): {} for period in (JUNE, DECEMBER) if period != missing
            }
            with self.assertRaisesRegex(ValueError, "全期"):
                residents.periods({"through_period": str(DECEMBER), "periods": entries})

    def test_correction_and_failed_download_preserve_complete_result(self):
        self.workbook(JUNE)
        self.workbook(DECEMBER)
        originals = {
            "001": self.root / f"{JUNE}.xlsx",
            "002": self.root / f"{DECEMBER}.xlsx",
        }
        june_entry = self.entry(originals["001"], "001")
        december_entry = self.entry(originals["002"], "002")
        spec = {
            "through_period": str(DECEMBER),
            "periods": {str(JUNE): june_entry, str(DECEMBER): december_entry},
            "tables": self.tables,
        }

        missing = False

        def fetch(url, path, previous, page_url):
            infid = "001" if "statInfId=001" in url else "002"
            if missing and infid == "002":
                raise HTTPError(url, 404, "Not Found", None, None)
            shutil.copyfile(originals[infid], path)
            return {
                "url": url,
                "page_url": page_url,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }

        with patch.object(residents.source_file, "fetch", side_effect=fetch):
            residents.fetch_local(None, spec, self.path)
            old_data, old_ledger = [self.path(t).read_bytes() for t in self.tables]
            self.workbook(DECEMBER, count=3)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                residents.fetch_local(None, spec, self.path)
            spec["periods"][str(DECEMBER)] = self.entry(
                originals["002"], "002", count=3
            )
            missing = True
            with self.assertRaises(HTTPError):
                residents.fetch_local(None, spec, self.path)
            self.assertEqual(
                [self.path(t).read_bytes() for t in self.tables], [old_data, old_ledger]
            )
            missing = False
            residents.fetch_local(None, spec, self.path)

        rows = pq.read_table(self.path(self.tables[0])).to_pylist()
        self.assertEqual({row["as_of_date"] for row in rows}, {JUNE, DECEMBER})
        self.assertEqual(
            sum(row["resident_count"] for row in rows if row["as_of_date"] == DECEMBER),
            144,
        )
