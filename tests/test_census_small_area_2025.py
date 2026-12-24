import contextlib

import duckdb
import pytest

from pipelines import census_small_area_2025 as small_area

ARTICLE = """<article class="stat-resource_list-item stat-resource_list-item-dataset">
<span class="stat-separator">人口等基本集計に関する集計</span><span class="stat-separator">{number}</span>
<span class="stat-separator">表題</span> / {pref}：都道府県
<span>公開（更新）日&nbsp;</span> 2026-12-01
<a href="/stat-search/file-download?statInfId={file}&amp;fileKind=1">CSV</a></article>"""

CSV = """1,第2表　男女別人口,,,,,,,,,,,,
2,,,,,,,,,,,,1) 注記,
3,,,,,,,,,,,,人口,世帯数
4,市区町村コード,町丁字コード,地域階層レベル,秘匿処理,秘匿先情報,合算地域,都道府県名,政令市・郡・振興局名,市区町村名,大字・町名,字・丁目名,総数,-
5,37201,-,1,,,,香川県,-,高松市,-,-,10,4
6,37201,017003,4,秘匿地域,024003,,香川県,-,高松市,朝日町,三丁目,X,X
"""


def page(entries, current=1, last=1):
    pagination = f'<div class="stat-paginate-index">{current}/{last}ページ</div>'
    return pagination + "".join(ARTICLE.format(number=n, pref=p, file=f) for n, p, f in entries)


def test_page_lists_files_by_table_and_prefecture():
    html = page([("1-2", "01", "000040520001"), ("8-1", "47", "000040520002")], 2, 3)
    assert small_area.parse_page(html, 2) == (
        {("1-2", "01"): ("000040520001", "2026-12-01"), ("8-1", "47"): ("000040520002", "2026-12-01")},
        3,
    )
    with pytest.raises(ValueError):
        small_area.parse_page(html, 1)


def test_missing_prefecture_stops(monkeypatch):
    entries = [(number, f"{pref:02}", "000040520001") for number in small_area.TABLES for pref in range(1, 47)]
    monkeypatch.setattr(small_area, "fetch", lambda *_, **__: page(entries).encode())
    monkeypatch.setattr(small_area, "INTERVAL", 0)
    with pytest.raises(ValueError, match="47"):
        small_area.fetch_files()


def test_csv_columns_join_measure_and_label():
    table = small_area.parse_csv(CSV.encode("cp932"))
    assert table.column_names[-3:] == ["字・丁目名", "人口_総数", "世帯数"]
    assert table.to_pylist()[1]["秘匿先情報"] == "024003"
    assert table["人口_総数"].to_pylist() == ["10", "X"]


def test_only_changed_files_are_fetched(monkeypatch, tmp_path):
    con = duckdb.connect()
    con.execute("ATTACH ':memory:' AS e_stat; CREATE SCHEMA e_stat._source")
    fetched = []

    def fetch(url, **_):
        fetched.append(url)
        return CSV.encode("cp932")

    def load(updated):
        fetched.clear()
        monkeypatch.setattr(small_area, "fetch_files", lambda: {("2", "01"): ("1", "a"), ("2", "37"): ("2", updated)})
        small_area.load_small_area_2025()
        return len(fetched)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(small_area, "TABLES", {"2": "census_2025_small_area_nationality"})
    monkeypatch.setattr(small_area, "INTERVAL", 0)
    monkeypatch.setattr(small_area, "fetch", fetch)
    monkeypatch.setattr(small_area, "working_catalog", lambda _: contextlib.nullcontext(con))
    assert [load("a"), load("a"), load("b")] == [2, 0, 1]
    assert con.execute("SELECT count(*) FROM e_stat._source.census_2025_small_area_nationality").fetchone() == (4,)
