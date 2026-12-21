import tempfile
import unittest
from datetime import date
from pathlib import Path

import pyarrow.parquet as pq
from openpyxl import Workbook

from pipelines import resident_registry as registry

AGES_2015 = [f"{a}歳～{a + 4}歳" for a in range(0, 100, 5)] + ["100歳以上"]
AGES_2014 = ["0～4歳"] + [f"{a}～{a + 4}" for a in range(5, 80, 5)] + ["80歳以上"]


class PopulationByAgeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def workbook(self, name, title, ages, rows, *, unit_row):
        """年齢階級別人口の表を、2021年からの2段見出し (unit_row) か1段見出しで作る。"""
        book = Workbook()
        sheet = book.active
        sheet.append([title])
        if unit_row:
            sheet.append([None, None, None, None, "総数", *ages])
            sheet.append(
                [
                    "団体コード",
                    "都道府県名",
                    "市区町村名",
                    "性別",
                    *["人"] * (len(ages) + 1),
                ]
            )
        else:
            sheet.append(
                ["団体コード", "都道府県名", "市区町村名", "性別", "総数", *ages]
            )
        for row in rows:
            sheet.append(row)
        sheet.append(["注1：非公表の内訳がある"])
        path = self.root / name
        book.save(path)
        return path

    def rows(self, ages, *, suppressed=False):
        n = len(ages)
        city = [None] * n if suppressed else [1] * n
        return [
            ["-", "合計", "-", "計", 2 * n, *[2] * n],
            ["-", "合計", "-", "男", n, *[1] * n],
            ["-", "合計", "-", "女", n, *[1] * n],
            ["010006", "北海道*" if suppressed else "北海道", "-", "計", n, *[1] * n],
            [
                "011002",
                "北海道",
                "札幌市*" if suppressed else "札幌市",
                "計",
                n,
                *city,
            ],
        ]

    def test_reads_two_header_layouts_into_long_rows(self):
        new = self.workbook(
            "26gsnen.xlsx",
            "令和8年1月1日住民基本台帳年齢階級別人口（市区町村別）（外国人住民）",
            AGES_2015,
            self.rows(AGES_2015, suppressed=True),
            unit_row=True,
        )
        old = self.workbook(
            "1404ssnen.xlsx",
            "平成26年1月1日住民基本台帳年齢階級別人口（市区町村別）（総計）※注記",
            AGES_2014,
            self.rows(AGES_2014),
            unit_row=False,
        )
        prefecture = self.workbook(
            "26gtnen.xlsx",
            "令和8年1月1日住民基本台帳年齢階級別人口（都道府県別）（外国人住民）",
            AGES_2015,
            self.rows(AGES_2015),
            unit_row=True,
        )
        out = self.root / "population_by_age.parquet"
        registry._build_population_by_age(
            [(2026, new), (2014, old), (2026, prefecture)], out
        )

        table = pq.read_table(out).to_pylist()
        self.assertEqual(len(table), 5 * len(AGES_2015) + 5 * len(AGES_2014))

        first = table[0]
        self.assertEqual(first["reference_date"], date(2014, 1, 1))
        self.assertEqual(first["resident_kind"], "total")
        self.assertEqual(first["area_level"], "national")
        self.assertIsNone(first["lg_code"])
        self.assertEqual(
            (first["sex"], first["age_from"], first["age_to"]), ("total", 0, 4)
        )

        top_2014 = [r for r in table if r["year"] == 2014 and r["age_to"] is None]
        self.assertEqual({r["age_from"] for r in top_2014}, {80})

        sapporo = [r for r in table if r["year"] == 2026 and r["lg_code"] == "011002"]
        self.assertEqual({r["municipality_name"] for r in sapporo}, {"札幌市"})
        self.assertEqual({r["resident_kind"] for r in sapporo}, {"foreign"})
        self.assertTrue(all(r["population"] is None for r in sapporo))
        self.assertEqual(sapporo[-1]["age_from"], 100)

        hokkaido = [r for r in table if r["year"] == 2026 and r["lg_code"] == "010006"]
        self.assertEqual(
            {(r["area_level"], r["pref_name"]) for r in hokkaido},
            {("prefecture", "北海道")},
        )

    def test_rejects_gap_in_age_groups(self):
        ages = [a for a in AGES_2015 if a != "50歳～54歳"]
        path = self.workbook(
            "26ssnen.xlsx",
            "令和8年1月1日住民基本台帳年齢階級別人口（市区町村別）（総計）",
            ages,
            self.rows(ages),
            unit_row=True,
        )
        with self.assertRaisesRegex(RuntimeError, "年齢階級が連続しない"):
            registry._parse_age(path, "total")

    def test_rejects_two_tables_for_same_year_and_kind(self):
        title = "令和8年1月1日住民基本台帳年齢階級別人口（市区町村別）（総計）"
        a = self.workbook(
            "a.xlsx", title, AGES_2015, self.rows(AGES_2015), unit_row=True
        )
        b = self.workbook(
            "b.xlsx", title, AGES_2015, self.rows(AGES_2015), unit_row=True
        )
        with self.assertRaisesRegex(RuntimeError, "2つある"):
            registry._build_population_by_age(
                [(2026, a), (2026, b)], self.root / "out.parquet"
            )


if __name__ == "__main__":
    unittest.main()
