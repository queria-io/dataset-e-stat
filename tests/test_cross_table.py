import io
import unittest
import zipfile

import openpyxl

from pipelines import cross_table

TABLE = {
    "header_rows": [2, 3],
    "first_row": 5,
    "keys": {"area": 1, "organization": 2},
    "items": "^(AS|C)_",
    "skip_dash": True,
}


def workbook(*rows) -> bytes:
    book = openpyxl.Workbook()
    for row in (
        ["第31表"],
        ["事項名", "産業", "AS_全産業", "AS_全産業", "05_鉱業", "C_鉱業"],
        ["項目名", "数", "事業所数", "従業者数", "事業所数", "事業所数"],
        ["地域", "経営組織", " "],
        *rows,
    ):
        book.active.append(row)
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


class ExcelTest(unittest.TestCase):
    def test_one_row_per_item(self):
        rows = cross_table.parse_excel(workbook(["01101_札幌市", "0_総数", 3, 12, 1, "-"]), TABLE, "x", "url").to_pylist()
        key = {"area": "01101_札幌市", "organization": "0_総数", "label": "x", "source_url": "url"}
        self.assertEqual(rows, [
            {**key, "item": "AS_全産業|事業所数", "value": "3"},
            {**key, "item": "AS_全産業|従業者数", "value": "12"},
        ])

    def test_stops_on_unknown_mark(self):
        with self.assertRaises(ValueError):
            cross_table.parse_excel(workbook(["01101_札幌市", "0_総数", "?", 1, 1, 1]), TABLE, None, "url")

    def test_keeps_only_matching_rows(self):
        table = {**TABLE, "rows": {"organization": "^0_"}}
        body = workbook(["01101_札幌市", "0_総数", 3, 12, 1, 1], ["01101_札幌市", "1_個人", 2, 5, 1, 1])
        rows = cross_table.parse_excel(body, table, None, "url").to_pylist()
        self.assertEqual({r["organization"] for r in rows}, {"0_総数"})


class GisTest(unittest.TestCase):
    def test_reads_small_area_csv(self):
        text = (
            "KEY_CODE,HYOSYO,CITYNAME,NAME,HTKSYORI,HTKSAKI,GASSAN,T001104001,T001104002\r\n"
            ",,,,,,,総数,Ａ管理的職業従事者\r\n"
            "13101001001,4,千代田区,丸の内一丁目,2,029001,,X,X\r\n"
        )
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            z.writestr("tblT001104C13.txt", text.encode("cp932"))
        rows = cross_table.parse_gis(out.getvalue(), "url").to_pylist()
        self.assertEqual([(r["item"], r["value"], r["merged_into"]) for r in rows], [
            ("総数", "X", "029001"), ("Ａ管理的職業従事者", "X", "029001"),
        ])


if __name__ == "__main__":
    unittest.main()
