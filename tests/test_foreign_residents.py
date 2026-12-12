import hashlib
import os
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
from scripts import check_local_updates

JUNE = date(2024, 6, 30)
DECEMBER = date(2024, 12, 31)
HEADER = ("国籍・地域", "在留資格", "性別", "年齢", "都道府県", "在留外国人数")
PREFECTURES = [f"{code}：{name}" for code, name in residents.PREFECTURE_NAMES.items()]
JUNE_ID = "000040228085"
DECEMBER_ID = "000040292372"
JUNE_PUBLISHED = "2024-12-13"
DECEMBER_PUBLISHED = "2025-07-11"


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
            "published_on": JUNE_PUBLISHED if infid == JUNE_ID else DECEMBER_PUBLISHED,
            "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
            "rows": len(PREFECTURES),
            "total": len(PREFECTURES) * count,
        }

    def test_current_layouts(self):
        for period in (JUNE, DECEMBER):
            with self.subTest(period=period):
                file = self.workbook(period)
                table = residents.parse_t1(file, period, self.entry(file, JUNE_ID))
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
            ("都道府県", "01：沖縄県"),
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
                    residents.parse_t1(file, DECEMBER, self.entry(file, DECEMBER_ID))

    def test_duplicate_wrong_period_and_total(self):
        file = self.workbook(JUNE, duplicate=True)
        with self.assertRaisesRegex(ValueError, "重複"):
            residents.parse_t1(file, JUNE, self.entry(file, JUNE_ID))
        file = self.workbook(JUNE)
        with self.assertRaisesRegex(ValueError, "データシート"):
            residents.parse_t1(file, DECEMBER, self.entry(file, JUNE_ID))
        with self.assertRaisesRegex(ValueError, "人数照合"):
            residents.parse_t1(file, JUNE, self.entry(file, JUNE_ID, count=3))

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
            JUNE_ID: self.root / f"{JUNE}.xlsx",
            DECEMBER_ID: self.root / f"{DECEMBER}.xlsx",
        }
        june_entry = self.entry(originals[JUNE_ID], JUNE_ID)
        december_entry = self.entry(originals[DECEMBER_ID], DECEMBER_ID)
        spec = {
            "through_period": str(DECEMBER),
            "catalog_modified_date": DECEMBER_PUBLISHED,
            "periods": {str(JUNE): june_entry, str(DECEMBER): december_entry},
            "tables": self.tables,
        }

        missing = False

        def fetch(url, path, previous, page_url):
            infid = JUNE_ID if f"statInfId={JUNE_ID}" in url else DECEMBER_ID
            if missing and infid == DECEMBER_ID:
                raise HTTPError(url, 404, "Not Found", None, None)
            shutil.copyfile(originals[infid], path)
            return {
                "url": url,
                "page_url": page_url,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }

        releases = {
            JUNE: (JUNE_ID, JUNE_PUBLISHED),
            DECEMBER: (DECEMBER_ID, DECEMBER_PUBLISHED),
        }
        with (
            patch.object(residents.catalog, "releases", return_value=releases),
            patch.object(residents.source_file, "fetch", side_effect=fetch),
        ):
            residents.fetch_local(None, spec, self.path)
            old_data, old_ledger = [self.path(t).read_bytes() for t in self.tables]
            self.workbook(DECEMBER, count=3)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                residents.fetch_local(None, spec, self.path)
            spec["periods"][str(DECEMBER)] = self.entry(
                originals[DECEMBER_ID], DECEMBER_ID, count=3
            )
            missing = True
            with self.assertRaisesRegex(ValueError, "再試行しても取得できない"):
                residents.fetch_local(None, spec, self.path)
            self.assertEqual(
                [self.path(t).read_bytes() for t in self.tables], [old_data, old_ledger]
            )
            with self.assertRaisesRegex(ValueError, "Parquet"):
                residents.validate_local(spec, self.path)
            missing = False
            residents.fetch_local(None, spec, self.path)
            residents.validate_local(spec, self.path)

        rows = pq.read_table(self.path(self.tables[0])).to_pylist()
        self.assertEqual({row["as_of_date"] for row in rows}, {JUNE, DECEMBER})
        self.assertEqual(
            sum(row["resident_count"] for row in rows if row["as_of_date"] == DECEMBER),
            144,
        )

    def test_removed_workbook_can_only_be_loaded_from_existing_catalog(self):
        first = self.entry(self.workbook(JUNE), JUNE_ID)
        latest_file = self.workbook(DECEMBER)
        latest = self.entry(latest_file, DECEMBER_ID)
        spec = {
            "through_period": str(DECEMBER),
            "catalog_modified_date": DECEMBER_PUBLISHED,
            "periods": {str(JUNE): first, str(DECEMBER): latest},
            "tables": self.tables,
        }

        def fetch(url, path, previous, page_url):
            self.assertIn(DECEMBER_ID, url)
            shutil.copyfile(latest_file, path)
            return {"url": url, "sha256": latest["sha256"]}

        with (
            patch.object(
                residents.catalog,
                "releases",
                return_value={DECEMBER: (DECEMBER_ID, DECEMBER_PUBLISHED)},
            ),
            patch.object(residents.source_file, "fetch", side_effect=fetch) as download,
        ):
            with self.assertRaisesRegex(ValueError, "配布一覧にありません"):
                residents.fetch_local(None, spec, self.path)
            download.assert_not_called()
            first["archived"] = True
            residents.fetch_local(None, spec, self.path)
            download.assert_called_once()

        target = self.root / "missing.sqlite"
        with (
            patch.dict(os.environ, {"FDL_WORKING": str(target)}),
            self.assertRaisesRegex(ValueError, f"{JUNE}: archived"),
        ):
            residents.validate_local(spec, self.path)
        self.assertFalse(target.exists())

    def test_catalog_stops_stale_manifest_before_download(self):
        spec = {
            "through_period": str(JUNE),
            "catalog_modified_date": JUNE_PUBLISHED,
            "periods": {str(JUNE): self.entry(self.workbook(JUNE), JUNE_ID)},
            "tables": self.tables,
        }
        releases = {
            JUNE: (JUNE_ID, JUNE_PUBLISHED),
            DECEMBER: (DECEMBER_ID, DECEMBER_PUBLISHED),
        }
        with (
            patch.object(residents.catalog, "releases", return_value=releases),
            patch.object(residents.source_file, "fetch") as download,
        ):
            with self.assertRaisesRegex(ValueError, "T1 が公開されました"):
                residents.fetch_local(None, spec, self.path)
            download.assert_not_called()
            spec["catalog_modified_date"] = DECEMBER_PUBLISHED
            with self.assertRaisesRegex(ValueError, "published_on"):
                residents.fetch_local(None, spec, self.path)

    def test_pinned_identifiers_validated_before_network(self):
        for field, invalid in (("stat_infid", 400228085), ("sha256", "NOT_A_SHA")):
            entry = self.entry(self.workbook(JUNE), JUNE_ID)
            entry[field] = invalid
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                residents.periods(
                    {
                        "through_period": str(JUNE),
                        "catalog_modified_date": JUNE_PUBLISHED,
                        "periods": {str(JUNE): entry},
                    }
                )


class CatalogTests(unittest.TestCase):
    def test_official_listing_distinguishes_t1_from_t2_and_follows_updates_by_period(
        self,
    ):
        def article(number, infid, updated, region):
            return f"""
            <article class="stat-resource_list-item stat-resource_list-item-dataset">
              <span class="stat-sp">調査年月&nbsp;&nbsp;</span>2024年12月
              <span class="stat-sp">公開（更新）日&nbsp;&nbsp;</span>{updated}
              <a href="/stat-search/file-download?statInfId={infid}&fileKind=0">EXCEL</a>
              <span class="stat-separator">{number}</span>
              <span class="stat-separator">在留外国人統計テーブルデータ（国籍・地域別　{region}　年齢・性別）</span>
            </article>
            """

        html = (
            '<div class="stat-paginate-index rig">1/2ページ</div>'
            + article("24-12-t1", DECEMBER_ID, DECEMBER_PUBLISHED, "都道府県別")
            + article("24-12-t2", "000040292373", "2025-07-28", "市区町村別")
        )
        found, last = residents.catalog.parse_page(html, 1)
        self.assertEqual(last, 2)
        self.assertEqual(found, {DECEMBER: (DECEMBER_ID, DECEMBER_PUBLISHED)})
        with self.assertRaisesRegex(ValueError, "ページが進まない"):
            residents.catalog.parse_page(html, 2)
        with self.assertRaisesRegex(ValueError, "配布情報"):
            residents.catalog.parse_page(html.replace("24-12-t1", "unknown"), 1)

        spec = {
            "title": "在留外国人統計",
            "fetcher": "foreign_residents",
            "periods": {
                str(DECEMBER): {
                    "stat_infid": DECEMBER_ID,
                    "published_on": DECEMBER_PUBLISHED,
                }
            },
        }
        with patch.object(residents.catalog, "releases", return_value=found):
            self.assertEqual(check_local_updates.changed_tables("unused", spec), [])
        corrected, _ = residents.catalog.parse_page(
            html.replace(DECEMBER_PUBLISHED, "2025-07-30"), 1
        )
        with patch.object(residents.catalog, "releases", return_value=corrected):
            lines = check_local_updates.changed_tables("unused", spec)
        self.assertIn("2025-07-30", lines[0])
        self.assertNotIn("2025-07-28", lines[0])
        body = check_local_updates.issue_body("foreign_residents", spec, lines)
        for expected in (
            "periods",
            "through_period",
            "archived: true",
            "CONTRIBUTING.md",
        ):
            self.assertIn(expected, body)
