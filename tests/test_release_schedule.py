import unittest
from datetime import date

from pipelines.release_schedule import months, parse_day, parse_page

ROW = """<li class="stat-list-row">
  <span class="stat-announce-keisaiday">
    {day}   </span>
  <span class="stat-announce-kikan">総務省</span>
  <span class="stat-announce-comment" data-toukei_cd="00200573" data-kensakuKouhyou_date="202701220830">
    <a tabindex="15" href="./release-calendar/detail/00200573/202701220830" target="_blank">
      消費者物価指数 全国(2026年12月分)
    </a></span></li>"""


class ReleaseScheduleTest(unittest.TestCase):
    def test_day(self):
        cases = {
            "2027-01-22 08:30": (date(2027, 1, 22), date(2027, 1, 22), "day", "08:30"),
            "2026-12-25": (date(2026, 12, 25), date(2026, 12, 25), "day", None),
            "2026-12月中旬": (date(2026, 12, 11), date(2026, 12, 20), "ten_days", None),
            "2027-02月下旬": (date(2027, 2, 21), date(2027, 2, 28), "ten_days", None),
            "2026-12月末 14:00": (date(2026, 12, 21), date(2026, 12, 31), "month_end", None),
            "2027-02月頃": (date(2027, 2, 1), date(2027, 2, 28), "month", None),
            "2027-02": (date(2027, 2, 1), date(2027, 2, 28), "month", None),
        }
        for text, expected in cases.items():
            self.assertEqual(tuple(parse_day(text).values()), expected, text)

    def test_unknown_day_stops(self):
        with self.assertRaises(RuntimeError):
            parse_day("未定")

    def test_page(self):
        [row] = parse_page(ROW.format(day="2027-01-22                 08:30"))
        self.assertEqual(row["title"], "消費者物価指数 全国(2026年12月分)")
        self.assertEqual(row["release_time"], "08:30")

    def test_changed_page_stops(self):
        with self.assertRaises(RuntimeError):
            parse_page(ROW.format(day="2027-01-22").replace("stat-announce-kikan", "x"))

    def test_months_cross_the_year(self):
        self.assertEqual(months(date(2026, 12, 26))[:5], ["202609", "202610", "202611", "202612", "202701"])


if __name__ == "__main__":
    unittest.main()
