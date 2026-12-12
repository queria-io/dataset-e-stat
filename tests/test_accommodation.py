import tempfile
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pyarrow.parquet as pq

from pipelines.accommodation import (
    ARCHIVE_URL,
    LIST_URL,
    ORIGIN,
    PREFECTURE_CODES,
    Release,
    discover_releases,
    parse_releases,
    parse_sheet,
    select_releases,
    source_file,
)

TODAY = date(2026, 12, 12)
SEPTEMBER = date(2026, 9, 1)


def release(year, month=1, status="final", suffix=""):
    return Release(date(year, month, 1), status, f"{ORIGIN}/{year}-{month}-{status}{suffix}.xlsx", LIST_URL)


def listing():
    return [release(year) for year in range(2015, 2026)] + [
        release(2026, month, "second_preliminary") for month in range(1, 10)
    ]


def rows(coded=True):
    return [
        ["第２表　施設所在地別延べ宿泊者数", None, None],
        ["並びに外国人延べ宿泊者数", None, "（人泊）"],
        [None, None, None],
        ["施設所在地（47区分\n及び運輸局等）", "延べ\n宿泊者数\n1)", "うち\n外国人延べ\n宿泊者数\n1)"],
        [None, None, None],
        [None, None, None],
        ["令和８年９月", 9870, 1400],
        *[[f"　{code if coded else ''}{name}", 210, 30] for name, code in PREFECTURE_CODES.items()],
        ["運輸局等（再掲）", None, None],
        ["北海道運輸局", 210, 30],
    ]


class ReleaseTests(unittest.TestCase):
    def test_listing_reads_only_workbooks_for_the_two_publication_types(self):
        html = """
        <a href="/kankocho/content/123.xlsx"><span>2026年（令和8年）9月分（第2次速報値）集計結果
          <span><img src="Excel.png"></span>［Excel:360KB］</span></a>
        <a href="/kankocho/content/124.xlsx">2025年（令和7年）１月～12月分（年の確定値）集計結果</a>
        <a href="/kankocho/content/125.xlsx">2026年（令和8年）10月分（第1次速報値）集計結果</a>
        <a href="/kankocho/content/126.xlsx">2025年（令和7年）１月～12月（年の確定値）</a>
        <a href="https://example.org/kankocho/content/127.xlsx">2026年（令和8年）10月分（第2次速報値）集計結果</a>
        """
        result = parse_releases(html, LIST_URL)
        self.assertEqual([(r.period, r.status) for r in result], [
            (SEPTEMBER, "second_preliminary"), (date(2025, 1, 1), "final"),
        ])

    def test_new_month_and_final_replacement(self):
        recent = listing()
        october = release(2026, 10, "second_preliminary")
        self.assertEqual(select_releases(recent + [october], TODAY)[-1], october)
        future = date(2027, 4, 30)
        final = release(2026)
        next_year = [release(2027, month, "second_preliminary") for month in (1, 2)]
        result = select_releases(recent + [october, final] + next_year, future)
        self.assertEqual([r for r in result if r.period.year == 2026], [final])
        self.assertEqual(len(final.months), 12)

    def test_missing_previous_month_or_annual_file_is_rejected(self):
        data = listing()
        for missing in (release(2025), release(2026, 5, "second_preliminary"), data[-1]):
            with self.subTest(missing=missing), self.assertRaises(ValueError):
                select_releases([r for r in data if r != missing], TODAY)

    def test_repeated_link_is_allowed_but_conflicting_ids_are_rejected(self):
        data = listing()
        self.assertEqual(select_releases(data + [data[-1]], TODAY), data)
        with self.assertRaisesRegex(ValueError, "2026-09.*重複"):
            select_releases(data + [release(2026, 9, "second_preliminary", "-other")], TODAY)

    def test_previous_year_archive_is_used_if_the_year_is_not_final(self):
        archive_page = ORIGIN + "/kankocho/page02_00022.html"
        pages = {
            LIST_URL: '<a href="/kankocho/content/101.xlsx">2026年（令和8年）1月分（第2次速報値）集計結果</a>',
            ARCHIVE_URL: f'<a href="{archive_page}">第２次速報値（2025年）</a>',
            archive_page: '<a href="/kankocho/content/102.xlsx">2025年（令和7年）12月分（第2次速報値）集計結果</a>',
        }
        with patch("pipelines.accommodation._page", side_effect=pages.__getitem__):
            releases = discover_releases(date(2026, 3, 1))
        self.assertEqual(releases[-1].period, date(2025, 12, 1))
        self.assertEqual(releases[-1].page_url, archive_page)


class WorkbookTests(unittest.TestCase):
    def test_full_names_with_and_without_original_code(self):
        self.assertEqual(
            parse_sheet(SimpleNamespace(values=rows()), SEPTEMBER),
            parse_sheet(SimpleNamespace(values=rows(coded=False)), SEPTEMBER),
        )

    def test_no_applicable_value_and_rounded_zero_are_distinct(self):
        data = rows()
        data[7][2] = "-"
        data[8][2] = 0
        values = parse_sheet(SimpleNamespace(values=data), SEPTEMBER)
        self.assertEqual((values["01"], values["02"]), ((210, None), (210, 0)))
        data[8][2] = None
        with self.assertRaisesRegex(ValueError, "不正な延べ宿泊者数"):
            parse_sheet(SimpleNamespace(values=data), SEPTEMBER)

    def test_missing_duplicate_or_wrongly_coded_prefectures(self):
        data = rows()
        with self.assertRaisesRegex(ValueError, "不足している都道府県"):
            parse_sheet(SimpleNamespace(values=data[:7] + data[8:]), SEPTEMBER)
        with self.assertRaisesRegex(ValueError, "重複"):
            parse_sheet(SimpleNamespace(values=data + [data[7]]), SEPTEMBER)
        data[7][0] = "02北海道"
        with self.assertRaisesRegex(ValueError, "不一致"):
            parse_sheet(SimpleNamespace(values=data), SEPTEMBER)

    def test_wrong_month_and_metric_are_rejected(self):
        data = rows()
        with self.assertRaisesRegex(ValueError, "見出し・単位"):
            parse_sheet(SimpleNamespace(values=data), date(2026, 8, 1))
        data[3][2] = "うち外国人実宿泊者数1)"
        with self.assertRaisesRegex(ValueError, "見出し・単位"):
            parse_sheet(SimpleNamespace(values=data), SEPTEMBER)

    def test_same_url_correction_adds_a_digest_and_retry_is_idempotent(self):
        url = listing()[-1].url
        original = {"url": url, "sha256": "original"}
        corrected = {"url": url, "sha256": "corrected"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source_file.parquet"
            source_file.write(path, [corrected, corrected], [original])
            self.assertEqual(pq.read_table(path)["sha256"].to_pylist(), ["original", "corrected"])


if __name__ == "__main__":
    unittest.main()
