"""watch_stats.yml の統計に、新しい統計表が公開されていないかを見る。

過去 7 日（--days で変えられる）に公開された統計表を getStatsList で探し、あれば
統計ごとに issue を立てる。同じ題の issue が開いていれば立て直さない。
取り込み済みの表の更新は check_local_updates.py が見るので、ここでは公開日で絞る。

    ESTAT_API_KEY=... python scripts/check_new_tables.py
    ESTAT_API_KEY=... python scripts/check_new_tables.py --dry-run --days 60

依存は標準ライブラリと PyYAML、issue を立てる gh だけ。
"""

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import traceback
import urllib.parse
from pathlib import Path

import yaml

if __package__:
    from . import check_reads
else:
    import check_reads

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.e-stat.go.jp/rest/3.0/app/json/getStatsList"
LIMIT = 100


def as_list(x) -> list:
    """1 件のときは dict、複数のときは list で返る項目を list にそろえる。"""
    items = [x] if isinstance(x, dict) else x if isinstance(x, list) else []
    return [i for i in items if isinstance(i, dict)]


def as_dict(x) -> dict:
    """該当が無いときなどに、dict の代わりに文字列や空が返る項目を dict にそろえる。"""
    return x if isinstance(x, dict) else {}


def text(x) -> str:
    """e-Stat の値は文字列か {"@code": ..., "$": ...} のどちらか。"""
    return x.get("$", "") if isinstance(x, dict) else str(x or "")


def fetch_page(
    app_id: str, stats_code: str, search_kind: int, since: dt.date | None, until: dt.date | None, start: int
) -> dict:
    params = {
        "appId": app_id,
        "statsCode": stats_code,
        "searchKind": search_kind,
        "limit": LIMIT,
        "startPosition": start,
    }
    if since is not None and until is not None:
        params["updatedDate"] = f"{since:%Y%m%d}-{until:%Y%m%d}"
    query = urllib.parse.urlencode(params)
    body = json.loads(check_reads.reads.read(f"{API}?{query}"))["GET_STATS_LIST"]
    status = int(body["RESULT"]["STATUS"])
    # 1 = 該当なし
    if status not in (0, 1, 2):
        raise RuntimeError(f"{stats_code}: e-Stat がエラー {status} を返した: {body['RESULT']['ERROR_MSG']}")
    listing = as_dict(body.get("DATALIST_INF"))
    if status == 1:
        if start != 1 or listing.get("TABLE_INF"):
            raise RuntimeError(f"{stats_code}: 該当なしと取得済みの一覧が矛盾")
        return {}
    rows = listing.get("TABLE_INF")
    if (not rows or not isinstance(rows, (dict, list))
            or (isinstance(rows, list) and not all(isinstance(t, dict) for t in rows))):
        raise RuntimeError(f"{stats_code}: 統計表一覧が不完全")
    return listing


def tables(
    app_id: str, stats_code: str, search_kind: int, since: dt.date | None = None, until: dt.date | None = None
) -> list[dict]:
    """更新期間を省略すると全期間の統計表を返す。"""
    if (since is None) != (until is None):
        raise ValueError("更新期間は開始日と終了日を両方指定してください")
    out, start = [], 1
    while True:
        listing = fetch_page(app_id, stats_code, search_kind, since, until, start)
        out += as_list(listing.get("TABLE_INF"))
        next_key = as_dict(listing.get("RESULT_INF")).get("NEXT_KEY")
        if not next_key:
            return out
        if int(next_key) <= start:
            raise RuntimeError(f"{stats_code}: NEXT_KEY {next_key} が {start} から進まない")
        start = int(next_key)


def new_tables(app_id: str, stat: dict, since: dt.date, until: dt.date) -> list[dict]:
    """since 以降に公開された（更新ではなく新しく出た）統計表。"""
    found = {
        t["@id"]: t
        for kind in stat.get("search_kinds", [1])
        for t in tables(app_id, stat["stats_code"], kind, since, until)
    }
    if any(not text(t.get("OPEN_DATE")) for t in found.values()):
        raise RuntimeError("統計表の公開日が不明")
    return [t for t in found.values() if text(t.get("OPEN_DATE")) >= f"{since:%Y-%m-%d}"]


def describe(t: dict) -> str:
    return f"  - {t['@id']} {text(t.get('TITLE'))}"


def issue_body(stat: dict, found: list[dict], since: dt.date, until: dt.date) -> str:
    """統計名（集計の種類）ごとに件数と公開日、表の例を 3 つまで並べる。"""
    groups: dict[str, list[dict]] = {}
    for t in sorted(found, key=lambda t: t["@id"]):
        groups.setdefault(text(t.get("STATISTICS_NAME")), []).append(t)
    sections = [
        "\n".join(
            [
                f"- {name}: {len(ts)} 件（公開 {', '.join(sorted({text(t.get('OPEN_DATE')) for t in ts}))}）",
                *[describe(t) for t in ts[:3]],
                *([f"  - ほか {len(ts) - 3} 件"] if len(ts) > 3 else []),
            ]
        )
        for name, ts in groups.items()
    ]
    return "\n".join(
        [
            f"{stat['title']}（{stat['stats_code']}）に、{since}〜{until} に公開された統計表が {len(found)} 件あります。",
            "取り込むかどうかを決め、取り込むなら tables.yml か local_tables.yml に足してください。",
            "",
            *sections,
            "",
            f"一覧: https://www.e-stat.go.jp/stat-search/database?toukei={stat['stats_code']}",
        ]
    )


def open_issue_exists(title: str) -> bool:
    out = subprocess.run(
        ["gh", "issue", "list", "--state", "open", "--search", f'"{title}" in:title', "--json", "title"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return any(i["title"] == title for i in json.loads(out))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--days", type=int, default=7)
    args = parser.parse_args()
    check_reads.reads = check_reads.scheduled(7 * 60)
    app_id = os.environ["ESTAT_API_KEY"]
    until = dt.date.today() - dt.timedelta(days=1)
    since = until - dt.timedelta(days=args.days - 1)
    watched = yaml.safe_load((ROOT / "watch_stats.yml").read_text())["stats"]
    # 1 つの統計で e-Stat が答えなくても、残りは見る。失敗は最後に終了コードで知らせる
    failed = []
    for stat in watched:
        try:
            found = new_tables(app_id, stat, since, until)
        except Exception as e:
            print(f"{stat['title']}: 取得できなかった: {e!r}", file=sys.stderr)
            traceback.print_exc()
            failed.append(stat["stats_code"])
            continue
        if not found:
            print(f"{stat['title']}: 新しい表なし")
            continue
        title = f"e-Stat に新しい統計表: {stat['title']}（{since}〜{until}）"
        body = issue_body(stat, found, since, until)
        print(f"{stat['title']}: {len(found)} 件\n{body}")
        if args.dry_run or open_issue_exists(title):
            continue
        subprocess.run(["gh", "issue", "create", "--title", title, "--body", body], check=True)
    if failed:
        raise SystemExit(f"取得できなかった統計: {failed}")
    check_reads.reads.finish()


if __name__ == "__main__":
    main()
