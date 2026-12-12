import unittest
from datetime import date

import pyarrow as pa

from pipelines.service_industry_sales import latest_required_month, normalize_units, validate_snapshot


def cells(*periods):
    return [
        {"tab": "001", "cat01": f"{industry:05d}", "area": "00000", "time": period, "value": 100.0}
        for period in periods for industry in range(48)
    ]


class ServiceIndustrySalesTest(unittest.TestCase):
    def setUp(self):
        self.periods = [f"202500{m:02d}{m:02d}" for m in range(1, 13)] + [
            f"202600{m:02d}{m:02d}" for m in range(1, 7)
        ] + ["2026900707", "2026900808", "2026900909"]
        self.previous = {date(2025, m, 1) for m in range(1, 13)} | {
            date(2026, m, 1) for m in range(1, 10)
        }
        self.today = date(2026, 12, 12)

    def validate(self, rows, previous=None, today=None):
        batches = [pa.Table.from_pylist(rows)] if rows else []
        validate_snapshot(batches, self.previous if previous is None else previous, today or self.today)

    def test_missing_months_of_a_loaded_snapshot(self):
        for periods in (self.periods[:-1], self.periods[:-3], self.periods[:1]):
            with self.subTest(latest=periods[-1]), self.assertRaisesRegex(ValueError, "取り込み済みの月"):
                self.validate(cells(*periods))

    def test_first_run_rejects_stale_initial_and_internal_gaps(self):
        with self.assertRaisesRegex(ValueError, "公表時期の下限"):
            self.validate(cells(*self.periods[:-1]), previous=set())
        for periods in (self.periods[1:], self.periods[:6] + self.periods[7:]):
            with self.subTest(periods=periods), self.assertRaisesRegex(ValueError, "連続していません"):
                self.validate(cells(*periods), previous=set())

    def test_empty_snapshot(self):
        with self.assertRaisesRegex(ValueError, "売上高がありません"):
            self.validate([])

    def test_normal_publication_lag_and_latest_month(self):
        with self.subTest(day=7):
            self.assertEqual(latest_required_month(date(2026, 12, 7)), date(2026, 8, 1))
            self.validate(cells(*self.periods[:-1]), previous=set(), today=date(2026, 12, 7))
        with self.subTest(day=8):
            self.assertEqual(latest_required_month(date(2026, 12, 8)), date(2026, 9, 1))
            self.validate(cells(*self.periods), previous=set(), today=date(2026, 12, 8))
        self.assertEqual(latest_required_month(date(2027, 1, 8)), date(2026, 10, 1))

    def test_revision_and_release(self):
        revised = self.periods[:-3] + ["2026000707", *self.periods[-2:], "2026901010"]
        rows = cells(*revised)
        rows[0]["value"] = 95.0  # 過去の確報値も遡及訂正できる。
        self.validate(rows)

    def test_null_and_duplicate_industry(self):
        rows = cells(*self.periods)
        invalid = [dict(rows[2], value=None), dict(rows[2], cat01=rows[1]["cat01"])]
        for row, error in zip(invalid, ("売上高が不正", "重複"), strict=True):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, error):
                self.validate(rows[:2] + [row] + rows[3:])

    def test_unit_resolution_and_unknown_units(self):
        metadata = [{"@id": "tab", "CLASS": {"@code": "001", "@unit": "百万円"}}]
        rows = [{}, {"@unit": "百万円"}]
        normalize_units(metadata, rows)
        self.assertEqual(rows, [{"@unit": "百万円"}] * 2)
        with self.assertRaisesRegex(ValueError, "売上高の単位"):
            normalize_units(metadata, [{}, {"@unit": "千円"}])
        with self.assertRaisesRegex(ValueError, "表章項目の単位"):
            normalize_units([{"@id": "tab", "CLASS": {"@code": "001", "@unit": "千円"}}], rows)
        with self.assertRaisesRegex(ValueError, "売上高の単位"):
            normalize_units([{"@id": "tab", "CLASS": {"@code": "001"}}], [{}])
