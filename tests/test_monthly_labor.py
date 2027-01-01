from datetime import date

import pytest

from pipelines.monthly_labor import KEYS, MEASURES, check_months, file_urls, industry_level, read_csv
from pipelines import monthly_labor


def csv(key, rows, header=None):
    header = header or KEYS + list(MEASURES[key])
    width = len(header)
    lines = [",".join(header)] + [",".join(r + [""] * (width - len(r))) for r in rows]
    return ("\r\n".join(lines) + "\r\n").encode("cp932")


def test_reads_codes_blanks_and_drops_annual_averages():
    table = read_csv(
        csv(
            "earnings_and_hours",
            [
                ["実数", "2026", "CY", "TL  ", "T", "0", "1"],
                ["実数", "2026", "10", "TL  ", "T", "0", "310293", "302027"],
                ["実数", "2026", "10", "E-1 ", "0", "2", "100", "100"],
            ],
        ),
        "earnings_and_hours",
    ).to_pylist()
    assert len(table) == 2
    assert table[0] | {"industry": "調査産業計", "industry_level": "total", "month": 10} == table[0]
    assert (table[0]["establishment_size"], table[0]["employment_type"]) == ("5人以上", "就業形態計")
    assert (table[0]["total_cash_earnings"], table[0]["special_cash_earnings"]) == (310293, None)
    assert (table[1]["industry_code"], table[1]["industry_level"]) == ("E-1", "subtotal")


def test_stops_on_unknown_code_or_header():
    with pytest.raises(RuntimeError, match="産業分類に知らないコード"):
        read_csv(csv("earnings_and_hours", [["実数", "2026", "10", "Z", "T", "0", "1"]]), "earnings_and_hours")
    header = KEYS + list(MEASURES["earnings_and_hours"])
    header[6], header[7] = header[7], header[6]
    with pytest.raises(RuntimeError, match="見出し"):
        read_csv(csv("earnings_and_hours", [["実数", "2026", "10", "TL", "T", "0", "1"]], header), "earnings_and_hours")


def test_stops_when_change_rows_are_missing():
    with pytest.raises(RuntimeError, match="種別"):
        read_csv(csv("indexes", [["指数", "2026", "10", "TL", "T", "0", "1"]]), "indexes")


def test_industry_levels():
    assert [industry_level(c) for c in ("TL", "E", "E09", "I-2")] == ["total", "section", "division", "subtotal"]


def test_months_must_be_continuous_and_recent(monkeypatch):
    monkeypatch.setitem(monthly_labor.TABLES, "earnings_and_hours", ("", (2026, 8), {"実数"}))
    row = lambda m: ["実数", "2026", m, "TL", "T", "0", "1"]
    full = read_csv(csv("earnings_and_hours", [row("08"), row("09"), row("10")]), "earnings_and_hours")
    check_months(full, "earnings_and_hours", date(2027, 2, 28))
    with pytest.raises(RuntimeError, match="遅れている"):
        check_months(full, "earnings_and_hours", date(2027, 3, 1))
    gap = read_csv(csv("earnings_and_hours", [row("08"), row("10")]), "earnings_and_hours")
    with pytest.raises(RuntimeError, match="続いていない"):
        check_months(gap, "earnings_and_hours", date(2026, 12, 1))


def test_picks_newest_current_series(monkeypatch):
    import json

    def item(category, survey_date, url, name):
        return {
            "DATASET": {
                "TITLE": {
                    "TABULATION_CATEGORY": category[0],
                    "TABULATION_SUB_CATEGORY1": category[1],
                    "TABULATION_SUB_CATEGORY2": category[2],
                    "SURVEY_DATE": survey_date,
                },
                "LANDING_PAGE": "page",
            },
            "RESOURCES": {"RESOURCE": {"TITLE": {"TABLE_NAME": name}, "FORMAT": "CSV", "URL": url}},
        }

    current = monthly_labor.CATEGORY
    old = (current[0], "（参考）令和３年12月以前に公表した結果等", "長期時系列表")
    actual, index = (monthly_labor.TABLES[k][0] for k in ("earnings_and_hours", "indexes"))
    items = [
        item(current, 202609, "sep", actual),
        item(current, 202610, "oct", actual),
        item(old, 202612, "old", actual),
        item(current, 202610, "index", index),
    ]
    body = {"GET_DATA_CATALOG": {"RESULT": {"STATUS": 0}, "DATA_CATALOG_LIST_INF": {"DATA_CATALOG_INF": items}}}
    monkeypatch.setattr(monthly_labor, "fetch", lambda *a, **k: json.dumps(body).encode())
    assert file_urls("x") == {"earnings_and_hours": ("oct", "page"), "indexes": ("index", "page")}
