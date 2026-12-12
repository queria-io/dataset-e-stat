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
    build_accommodation,
    check_previous_coverage,
    discover_releases,
    next_release_deadline,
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
        <a href="/kankocho/content/128.xls">2026年（令和8年）10月分（第2次速報値）集計結果</a>
        """
        result = parse_releases(html, LIST_URL)
        self.assertEqual([(r.period, r.status) for r in result], [
            (SEPTEMBER, "second_preliminary"), (date(2025, 1, 1), "final"),
        ])

    def test_nested_archive_url_and_correction_note_keep_the_survey_period(self):
        path = "/kankocho/tokei_hakusyo/shukuhakutokei/content/001725251.xlsx"
        html = f'<a href="{path}">2023年（令和5年）12月分（第2次速報値）集計結果［Excel:378KB］</a>'
        result, = parse_releases(html, LIST_URL)
        self.assertEqual((result.url, result.period), (ORIGIN + path, date(2023, 12, 1)))
        updated, = parse_releases(
            '<a href="/kankocho/content/001725251.xlsx">'
            '2024年（令和6年）1月分（第2次速報値）集計結果（2024年4月1日訂正）</a>', LIST_URL
        )
        self.assertNotEqual(result.filename, updated.filename)

    def test_latest_month_allows_week_after_nominal_month_end(self):
        self.assertEqual(next_release_deadline(date(2026, 3, 1)), date(2026, 7, 7))
        self.assertEqual(next_release_deadline(date(2026, 11, 1)), date(2027, 3, 7))
        for day in (1, 7):
            self.assertEqual(select_releases(listing(), date(2027, 1, day)), listing())
        with self.assertRaisesRegex(ValueError, "想定範囲外"):
            select_releases(listing(), date(2027, 1, 8))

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
        check_previous_coverage(result, [(SEPTEMBER, "second_preliminary")])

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

    def test_existing_coverage_failures_happen_before_file_or_ledger_access(self):
        cases = [
            (listing(), TODAY, (date(2026, 10, 1), "second_preliminary"), "欠月.*2026-10"),
            (
                listing() + [release(2026, m, "second_preliminary") for m in range(10, 13)]
                + [release(2027, m, "second_preliminary") for m in range(1, 6)],
                date(2027, 7, 2),
                (date(2026, 12, 1), "final"),
                "逆戻り.*2026-12",
            ),
        ]
        for release_list, today, previous, message in cases:
            with (
                self.subTest(previous=previous),
                tempfile.TemporaryDirectory() as directory,
                patch("pipelines.accommodation.discover_releases", return_value=release_list),
                patch("pipelines.accommodation.previous_coverage", return_value=[previous]),
                patch.object(source_file, "fetch") as fetch,
                patch.object(source_file, "previous_rows") as ledger,
            ):
                with self.assertRaisesRegex(ValueError, message):
                    build_accommodation(directory, today=today)
                fetch.assert_not_called()
                ledger.assert_not_called()
                self.assertEqual(list(Path(directory).iterdir()), [])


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
            parse_sheet(SimpleNamespace(values=data[:54] + [data[7]] + data[54:]), SEPTEMBER)
        data[7][0] = "02北海道"
        with self.assertRaisesRegex(ValueError, "不一致"):
            parse_sheet(SimpleNamespace(values=data), SEPTEMBER)

    def test_transport_and_footnotes_are_outside_prefecture_rows(self):
        data = rows()
        data.extend([["2026年1月から", None, None], ["10)注記", None, None]])
        self.assertEqual(len(parse_sheet(SimpleNamespace(values=data), SEPTEMBER)), 48)
        self.assertEqual(len(parse_sheet(SimpleNamespace(values=data[:54] + data[-2:]), SEPTEMBER)), 48)
        data[7][0] = "01北海道の誤記"
        with self.assertRaisesRegex(ValueError, "都道府県コードに対応しない"):
            parse_sheet(SimpleNamespace(values=data), SEPTEMBER)

    def test_no_total_with_positive_foreign_count_is_rejected_for_any_region(self):
        for index in (6, 7):
            with self.subTest(index=index):
                data = rows()
                data[index][1] = "-"
                data[index][2] = 0
                parse_sheet(SimpleNamespace(values=data), SEPTEMBER)
                data[index][2] = 10
                with self.assertRaisesRegex(ValueError, "総数を超えている"):
                    parse_sheet(SimpleNamespace(values=data), SEPTEMBER)

    def test_integral_float_is_accepted_without_rounding_other_cells(self):
        data = rows()
        data[7][1:3] = 210.0, 30.0
        total, foreign = parse_sheet(SimpleNamespace(values=data), SEPTEMBER)["01"]
        self.assertEqual((total, foreign), (210, 30))
        self.assertIs(type(total), int)
        for invalid in (210.1, float("nan"), float("inf"), True):
            data[7][1] = invalid
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "不正な延べ宿泊者数"):
                parse_sheet(SimpleNamespace(values=data), SEPTEMBER)

    def test_snapshot_update_is_atomic_if_ledger_write_fails(self):
        fetched = {"url": listing()[-1].url, "sha256": "test"}
        with (
            tempfile.TemporaryDirectory() as directory,
            patch("pipelines.accommodation.discover_releases", return_value=listing()),
            patch("pipelines.accommodation.previous_coverage", return_value=[]),
            patch("pipelines.accommodation.parse_workbook", return_value=[]),
            patch.object(source_file, "previous_rows", return_value=[]),
            patch.object(source_file, "fetch", return_value=fetched),
        ):
            dest = Path(directory)
            current = dest / "current"
            build_accommodation(directory, today=TODAY)
            before = current.readlink()
            with patch.object(source_file, "write", side_effect=OSError("ledger write failed")):
                with self.assertRaisesRegex(OSError, "ledger write failed"):
                    build_accommodation(directory, today=TODAY)
            self.assertEqual(current.readlink(), before)
            self.assertEqual(set(p.name for p in (dest / before).iterdir()), {
                "prefecture_monthly.parquet", "source_file.parquet",
            })
            self.assertEqual(set(p.name for p in dest.iterdir()), {"current", before.name})
            build_accommodation(directory, today=TODAY)
            self.assertNotEqual(current.readlink(), before)
            self.assertFalse((dest / before).exists())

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
