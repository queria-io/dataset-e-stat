import io
import unittest

import openpyxl

from pipelines import economic_census_2024 as census

URL = "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040389374&fileKind=0"


def workbook(rows, title="第３表　産業(大分類)、経営組織(3区分)別民営事業所数、従業者数及び売上（収入）金額") -> bytes:
    book = openpyxl.Workbook()
    for row in (
        ["令和６年経済センサス‐基礎調査"], [title], *[["注"]] * 7,
        [None, None, None, "表章項目", *census.MEASURES],
        [None, None, None, "表章単位", "事業所", "人", "百万円"],
        [*census.HEADER, " "],
        *rows,
    ):
        book.active.append(row)
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


class ParseTest(unittest.TestCase):
    def test_keeps_cells_as_text(self):
        rows = census.parse(workbook([["2", "01202_函館市", "I_卸売業、小売業", "0_総数", 3, "-", "X"]]), URL)
        self.assertEqual(rows, [{
            "area_kind": "2", "area": "01202_函館市", "industry": "I_卸売業、小売業", "organization": "0_総数",
            "establishments": "3", "employees": "-", "sales_million_yen": "X", "source_url": URL,
        }])

    def test_unknown_mark_fails(self):
        with self.assertRaises(ValueError):
            census.parse(workbook([["2", "01202_函館市", "I_卸売業、小売業", "0_総数", 3, "？", "X"]]), URL)

    def test_changed_layout_fails(self):
        with self.assertRaises(ValueError):
            census.parse(workbook([], title="第４表"), URL)


if __name__ == "__main__":
    unittest.main()
