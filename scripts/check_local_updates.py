"""手元で取り込んだ統計表 (local_tables.yml) の e-Stat 側の更新日を見張る。

CI の Sync はこれらの表を e-Stat から取らないので、e-Stat 側で直されても気付けない。
毎週 e-Stat の更新日を記録と比べ、変わった表があればグループごとに issue を立てる。
同じ題の issue が開いていれば立て直さない。

    ESTAT_API_KEY=... python scripts/check_local_updates.py          # 比べて issue を立てる
    ESTAT_API_KEY=... python scripts/check_local_updates.py --dry-run

依存は標準ライブラリと PyYAML、issue を立てる gh だけ。プロジェクトの依存
(dbt・dlt) は不要。
"""

import csv
import io
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import yaml

if __package__:
    from . import business_register_catalog, check_new_tables, check_reads, foreign_residents_catalog
else:
    import business_register_catalog, check_new_tables, check_reads, foreign_residents_catalog

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.e-stat.go.jp/rest/3.0/app/json/getStatsData"
CATALOG_API = "https://api.e-stat.go.jp/rest/3.0/app/json/getDataCatalog"
MUNICIPALITY_CHANGES = "https://www.e-stat.go.jp/municipalities/cities/absorption-separation-of-municipalities"


def updated_date(app_id: str, stats_data_id: str) -> str:
    """統計表の更新日を返す。データは 1 件だけ、メタ情報は付けずに取る。"""
    query = urllib.parse.urlencode(
        {"appId": app_id, "statsDataId": stats_data_id, "limit": 1, "metaGetFlg": "N"}
    )
    body = json.loads(check_reads.reads.read(f"{API}?{query}"))["GET_STATS_DATA"]
    status = int(body["RESULT"]["STATUS"])
    if status != 0:
        raise RuntimeError(f"{stats_data_id}: e-Stat がエラー {status} を返した: {body['RESULT']['ERROR_MSG']}")
    value = body["STATISTICAL_DATA"]["TABLE_INF"]["UPDATED_DATE"]
    if not isinstance(value, str) or not value.strip():
        raise RuntimeError(f"{stats_data_id}: 統計表の更新日が不明")
    return value


def catalog_modified_date(app_id: str, stats_code: str, catalog_filter: dict | None = None) -> str:
    """統計表ファイルで配られる統計の、全ファイルの最終更新日の最大。

    新しい年度のファイルが出ても、過去のファイルが直っても進む。
    pipelines/kaigo_insurance.py の catalog_modified_date と同じ定義。

    catalog_filter があれば、表の分類（category・sub_category）が一致し、調査年が
    through_year 以前のデータセットだけを見る。毎月差し替わる新しい年の分を CI が取る
    統計 (pipelines/trade.py) で、手元で取り込んだ年だけを見張るため。
    """
    latest = ""
    start = 1
    while True:
        params = {"appId": app_id, "statsCode": stats_code, "limit": 100, "startPosition": start}
        if catalog_filter:
            # 絞らずに一覧すると数分かかる統計がある (貿易統計で 8 分)。表の名前と年で先に絞る
            params["searchWord"] = catalog_filter["sub_category"]
            params["surveyYears"] = f"198001-{catalog_filter['through_year']}12"
            params["dataType"] = catalog_filter["data_type"]
        query = urllib.parse.urlencode(params)
        body = json.loads(check_reads.reads.read(f"{CATALOG_API}?{query}"))["GET_DATA_CATALOG"]
        status = int(body["RESULT"]["STATUS"])
        if status not in (0, 2):
            raise RuntimeError(f"{stats_code}: e-Stat がエラー {status} を返した: {body['RESULT']['ERROR_MSG']}")
        listing = body["DATA_CATALOG_LIST_INF"]
        items = listing["DATA_CATALOG_INF"]
        for item in [items] if isinstance(items, dict) else items:
            if catalog_filter and not _matches(item["DATASET"]["TITLE"], catalog_filter):
                continue
            resources = item["RESOURCES"]["RESOURCE"]
            for r in [resources] if isinstance(resources, dict) else resources:
                latest = max(latest, r["LAST_MODIFIED_DATE"])
        next_key = listing.get("RESULT_INF", {}).get("NEXT_KEY")
        if not next_key:
            if not latest:
                raise RuntimeError(f"{stats_code}: 更新日のあるファイルがない")
            return latest
        if int(next_key) <= start:
            raise RuntimeError(f"{stats_code}: NEXT_KEY {next_key} が startPosition {start} から進まない")
        start = int(next_key)


def latest_municipality_change() -> str:
    """e-Stat「市区町村を探す」の廃置分合等の一覧の、最新の施行日。

    pipelines/municipality_history.py の events と同じ一覧を、施行日の列だけで取る。
    """
    today = date.today()
    params = [
        ("form_id", "city_merger_form"),
        *((f"pf[{p}]", str(p)) for p in range(1, 48)),
        *((f"city_kd[{k}]", str(k)) for k in (4, 5, 6, 7)),
        *((f"reason_kd[{k}]", str(k)) for k in (1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16)),
        ("item[]", "htCodeSDate"),
        ("sort[]", "htCode-asc"),
        ("keyword_kd", "code"),
        ("source", "setup"),
        ("border_kd", "0"),
        ("year_from", "1970"),
        ("month_from", "4"),
        ("day_from", "1"),
        # 画面で選べる日付しか受け付けない (先の年を渡すと CSV ではなく画面が返る)
        ("year_to", str(today.year)),
        ("month_to", str(today.month)),
        ("day_to", str(today.day)),
        ("file_format", "csv"),
        ("charset", "UTF-8"),
        ("bom", "0"),
        ("op", "download"),
    ]
    url = f"{MUNICIPALITY_CHANGES}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url, headers={"User-Agent": "dataset-e-stat (+https://github.com/queria-io/dataset-e-stat)"}
    )
    with urllib.request.urlopen(req, timeout=120) as res:
        rows = list(csv.DictReader(io.StringIO(res.read().decode("utf-8"))))
    if not rows or "廃置分合等施行年月日" not in rows[0]:
        raise RuntimeError("廃置分合等の一覧が CSV で返らなかった")
    return max(r["廃置分合等施行年月日"] for r in rows)


def _matches(title: dict, catalog_filter: dict) -> bool:
    return (
        title["TABULATION_CATEGORY"] == catalog_filter["category"]
        and title["TABULATION_SUB_CATEGORY1"] == catalog_filter["sub_category"]
        and int(str(title["SURVEY_DATE"])[:4]) <= int(catalog_filter["through_year"])
    )


def changed_tables(app_id: str, group: dict) -> list[str]:
    if group.get("fetcher") == "foreign_residents":
        return foreign_residents_catalog.changes(group, foreign_residents_catalog.releases())
    if group.get("fetcher") == "business_register":
        return business_register_catalog.changes(group, business_register_catalog.releases())
    if group.get("fetcher") == "municipality_history":
        # 統計表データベースに無い「市区町村を探す」の一覧。廃置分合等の最新の施行日で見る
        now = latest_municipality_change()
        if now == str(group["catalog_modified_date"]):
            return []
        return [f"- 廃置分合等の最新の施行日: {group['catalog_modified_date']} → {now}"]
    if "stats_code" in group:
        # 統計表ファイルで配られる統計 (fetcher のあるグループ)。表ごとの更新日が無いので
        # 統計全体の最終更新日で見る
        now = catalog_modified_date(app_id, group["stats_code"], group.get("catalog_filter"))
        # YAML で引用符を落とすと date になるので、文字列に揃えて比べる
        if now == str(group["catalog_modified_date"]):
            return []
        return [f"- 統計表ファイル（{group['stats_code']}）: {group['catalog_modified_date']} → {now}"]
    # 大きい表は 1 件の照会でも時間がかかる。全期間の一覧から表 ID で更新日を引く。
    dates = {}
    if code := group.get("list_stats_code"):
        for table in check_new_tables.tables(app_id, code, 1):
            table_id = table["@id"]
            value = check_new_tables.text(table.get("UPDATED_DATE"))
            if table_id in dates and dates[table_id] != value:
                raise RuntimeError(f"{table_id}: 一覧の更新日が一致しない")
            dates[table_id] = value
    lines = []
    for t in group["tables"]:
        # 毎期更新される統計表の過去の期だけを取った表。表の更新日は新しい期が出るたびに進むが、
        # 取った期の値は変わらないので見張らない
        if t.get("watch") is False:
            continue
        table_id = t["stats_data_id"]
        now = dates.get(table_id) or updated_date(app_id, table_id)
        # YAML で引用符を落とすと updated_date が date になるので、文字列に揃えて比べる
        if now != str(t["updated_date"]):
            lines.append(f"- {t['name']}（{t['stats_data_id']}）: {t['updated_date']} → {now}")
    return lines


def issue_body(name: str, group: dict, lines: list[str]) -> str:
    if group.get("fetcher") == "foreign_residents":
        return "\n".join([
            f"{group['title']}の配布情報が変わりました。",
            "",
            *lines,
            "",
            "1. local_tables.yml の periods を照合し、新期なら through_period も進める。訂正は該当期の配布ID・公開（更新）日・SHA-256・明細行数と第1表総数を確認する。",
            "2. 配布が終わった期は設定から消さず、取込済みの明細と出典があることを確認して archived: true を付ける。",
            "3. CONTRIBUTING.md の在留外国人統計の手順に従い、日付をそろえて fetch とローカル検証を行う。",
        ])
    return "\n".join(
        [
            f"{group['title']}（local_tables.yml の {name}）の統計表が e-Stat で更新されました。",
            "",
            *lines,
            "",
            "取り込み直す手順:",
            "",
            "1. local_tables.yml の updated_date（統計表ファイルのグループは catalog_modified_date と各表の updated_date）を新しい日付に直す",
            f"2. `uv run --env-file .env python load_local.py fetch {name}`",
            "3. CI の Sync が走っていないときに `uv lock --upgrade-package fdl-cli && uv sync` のあと "
            f"`FDL_TOKEN=... scripts/build.sh --env-file .env python load_local.py load {name}`",
            "4. 1 の変更を PR にする",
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
    dry_run = "--dry-run" in sys.argv[1:]
    check_reads.reads = check_reads.scheduled(15 * 60)
    app_id = os.environ["ESTAT_API_KEY"]
    groups = yaml.safe_load((ROOT / "local_tables.yml").read_text())["groups"]
    # 1 つのグループで e-Stat が答えなくても (障害、表の差し替えで ID が消えた など)、
    # 残りのグループは見て issue を立てる。失敗は最後に終了コードで知らせる
    failed = []
    for name, group in groups.items():
        try:
            lines = changed_tables(app_id, group)
        except Exception as e:
            print(f"{name}: 更新日を取れなかった: {e}", file=sys.stderr)
            failed.append(name)
            continue
        if not lines:
            print(f"{name}: 変わりなし")
            continue
        title = f"e-Stat の統計表が更新された: {name}"
        body = issue_body(name, group, lines)
        print(f"{name}: 更新あり\n{body}")
        if dry_run or open_issue_exists(title):
            continue
        subprocess.run(["gh", "issue", "create", "--title", title, "--body", body], check=True)
    if failed:
        raise SystemExit(f"更新日を取れなかったグループ: {failed}")
    check_reads.reads.finish()


if __name__ == "__main__":
    main()
