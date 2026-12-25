import io
import unittest

import openpyxl

from pipelines import business_register as register
from scripts import business_register_catalog as catalog

URL = "https://www.stat.go.jp/info/kenkyu/jsdb/zuhyou/2023_d1_2.xlsx"
PAGE = "https://www.stat.go.jp/info/kenkyu/jsdb/register_5.html"


def workbook(rows, organizations=register.ORGANIZATIONS) -> bytes:
    blank = [None] * len(register.KEYS)
    book = openpyxl.Workbook()
    sheet = book.active
    for row in (
        ["令和５年次フレームを活用した中間年経済構造統計（試算値）　事業所に関する集計"],
        ["第１－２表　産業（大分類）、経営組織（５区分）別事業所数、従業者数及び常用雇用者数"],
        [],
        blank + ["経営組織"] * 24,
        blank + [o for o in organizations for _ in register.MEASURES],
        blank + list(register.MEASURES) * len(organizations),
        blank + ["事業所", "人", "人"] * len(organizations),
        list(register.KEYS),
        *rows,
    ):
        sheet.append(row)
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def row(area_kind, area, depth, code, industry, first=(3, 12, 9)):
    return [area_kind, area, depth, code, industry, *first, *["-"] * 21]


class ParseTest(unittest.TestCase):
    def test_one_row_per_organization(self):
        body = workbook([
            row("a", "00000_全国", "1", "AS", "AS_全産業"),
            row("0", "01101_札幌市中央区", "3", "G1", "G1_情報通信業（通信業，放送業，映像・音声・文字情報制作業）", ("X", "...", 0)),
        ])
        rows = register.parse(body, 2023, URL, PAGE)
        self.assertEqual(len(rows), 2 * len(register.ORGANIZATIONS))
        self.assertEqual(
            rows[0],
            {
                "year": 2023, "area_kind": "a", "area": "00000_全国", "industry_depth": "1",
                "industry_code": "AS", "industry": "AS_全産業", "organization": "0_総数",
                "establishments": "3", "employees": "12", "regular_employees": "9",
                "source_url": URL, "page_url": PAGE,
            },
        )
        self.assertEqual([r["organization"] for r in rows[:8]], list(register.ORGANIZATIONS))
        self.assertEqual({r["establishments"] for r in rows[1:8]}, {"-"})
        ward = rows[8]
        self.assertEqual((ward["establishments"], ward["employees"], ward["regular_employees"]), ("X", "...", "0"))

    def test_changed_layout_fails(self):
        swapped = (register.ORGANIZATIONS[1], register.ORGANIZATIONS[0], *register.ORGANIZATIONS[2:])
        with self.assertRaisesRegex(ValueError, "見出し"):
            register.parse(workbook([row("a", "00000_全国", "1", "AS", "AS_全産業")], swapped), 2023, URL, PAGE)

    def test_unexpected_cells_fail(self):
        cases = {
            "数でも記号でもない": [row("a", "00000_全国", "1", "AS", "AS_全産業", (1.5, 1, 1))],
            "地域か産業": [row("a", "00000_全国", "1", "AS", "AR_全産業（S_公務を除く）")],
            "同じ地域と産業": [row("a", "00000_全国", "1", "AS", "AS_全産業")] * 2,
            "行が無い": [],
        }
        for message, rows in cases.items():
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                register.parse(workbook(rows), 2023, URL, PAGE)


class CatalogTest(unittest.TestCase):
    INDEX = (
        '<a href="/info/kenkyu/jsdb/register_5.html">令和5年次フレーム集計</a>'
        '<a href="/info/kenkyu/jsdb/register_4.html">令和4年次フレーム集計</a>'
        '<a href="/info/kenkyu/jsdb/register_2.html">令和2年次フレーム集計</a>'
        '<a href="/info/kenkyu/jsdb/register.html">令和元年次フレーム集計</a>'
    )

    def test_index_keeps_frames_from_2022(self):
        self.assertEqual(
            catalog.parse_index(self.INDEX),
            {
                2022: "https://www.stat.go.jp/info/kenkyu/jsdb/register_4.html",
                2023: "https://www.stat.go.jp/info/kenkyu/jsdb/register_5.html",
            },
        )
        with self.assertRaisesRegex(ValueError, "公表ページ"):
            catalog.parse_index(self.INDEX.replace("令和5", "令和3").replace("令和4", "令和1"))

    def test_table_url(self):
        html = '<a href="/info/kenkyu/jsdb/zuhyou/2023_d1_1.xlsx">1</a><a href="/info/kenkyu/jsdb/zuhyou/2023_d1_2.xlsx">2</a>'
        self.assertEqual(catalog.table_url(html, PAGE, 2023), URL)
        with self.assertRaisesRegex(ValueError, "リンク"):
            catalog.table_url(html, PAGE, 2024)

    def test_changes_compare_latest_modified_date(self):
        found = [{"year": 2022, "modified": "2026-02-16"}, {"year": 2023, "modified": "2026-03-01"}]
        self.assertEqual(catalog.changes({"catalog_modified_date": "2026-03-01"}, found), [])
        (line,) = catalog.changes({"catalog_modified_date": "2026-02-16"}, found)
        self.assertIn("2026-02-16 → 2026-03-01", line)


if __name__ == "__main__":
    unittest.main()
