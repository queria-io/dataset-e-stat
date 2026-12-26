import io
import unittest

import openpyxl

from pipelines.cancer_registry import parse
from pipelines.estat_files import PREFECTURE_CODES

AGES = [f"{a}-{a + 4}歳" for a in range(0, 100, 5)] + ["100歳以上", "不詳"]
AREAS = ["全国", *dict.fromkeys(name for _, name in PREFECTURE_CODES.values()), "外国", "不詳"]


def workbook(sexes, first="2023年", change=None) -> bytes:
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.append([first, "性別", "都道府県", "総数", *AGES])
    for sex in sexes:
        for area in AREAS:
            row = [1, sex, area, len(AGES), *[1] * len(AGES)]
            sheet.append(change(row) if change else row)
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


class ParseTest(unittest.TestCase):
    def test_rows(self):
        rows = parse(2023, 4, workbook(["男", "女", "総数"]), "x")
        self.assertEqual(len(rows), 3 * 50 * 22)
        self.assertEqual((rows[0]["site"], rows[0]["sex"], rows[0]["area"], rows[0]["age_class"]), ("胃", "male", "00000", "0-4歳"))
        self.assertEqual({r["area_name"] for r in rows if r["area"] is None}, {"外国", "不詳"})

    def test_old_header(self):
        self.assertEqual(len(parse(2016, 19, workbook(["男", "総数"], "id"), "x")), 2 * 50 * 22)

    def test_total_must_match_ages(self):
        with self.assertRaisesRegex(RuntimeError, "総数と違う"):
            parse(2023, 4, workbook(["男", "女", "総数"], change=lambda r: [*r[:3], 99, *r[4:]]), "x")

    def test_wrong_year(self):
        with self.assertRaisesRegex(RuntimeError, "見出し"):
            parse(2022, 4, workbook(["男", "女", "総数"]), "x")

    def test_missing_sex(self):
        with self.assertRaisesRegex(RuntimeError, "そろわない"):
            parse(2023, 4, workbook(["女", "総数"]), "x")
