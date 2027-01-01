# ビルドと更新

データセットの概要は [README.md](README.md) にあります。ここにはこのリポジトリでデータセットをビルド・更新する手順を書きます。

## 更新

```bash
uv sync
bash scripts/build.sh
```

## 新しい統計表の公開に気付く（watch_stats.yml）

Check updates のワークフローは毎週月曜に、`watch_stats.yml` に載せた統計について、過去 7 日に
新しく公開された統計表を e-Stat の統計表情報（getStatsList）で探します。見つかったら統計ごとに
issue を立てます。国勢調査の町丁・字別のような小地域の表は `search_kinds: [1, 2]` で探します。
取り込むと決めたら、表を `tables.yml` か `local_tables.yml` に足します。

見張る統計を足すときは `watch_stats.yml` に政府統計コードを足します。毎月・毎週の表が出る統計
（家計調査・人口推計など）は issue が多くなるので入れません。手で回すときは Actions の画面から
Check updates を実行し、`days` で探す日数を、`dry_run` で issue を立てずに結果だけ出すかを選びます。

交通事故統計月報の表4-1は、日次 Apply が `getDataCatalog` で新しい月と更新されたファイルを確認し、
対象 CSV を取り直します。ファイル内容の変更は取得時の SHA-256 で記録します。
範囲と検査条件は[交通事故統計月報](docs/traffic_accident/index.md)に記載しています。

漁業・養殖業生産統計、木材統計調査、特用林産物生産統計調査は、統計表データベースに無い年があるので Excel を取得します。
2024年（きのこは2025年）までの統計表 ID は `fishery_forestry_files.yml` に載せ、それより新しい年は e-Stat のファイル一覧から
毎回探します。知らない見出しや、年の抜けがあると止まります（`pipelines/estat_files.py`）。

全国がん登録の年齢階級別罹患数（22-A）は、毎日 e-Stat のファイル一覧からすべての年の Excel を探して取得します。
26 部位がそろわない年や、年齢階級の和が総数と合わない行があると止まります（`pipelines/cancer_registry.py`）。

宿泊旅行統計調査の第2表は、日次 Apply が観光庁の公表ページから年確定と第2次速報の Excel を取得します。
年確定が公表された年は全12か月を置き換えます。[宿泊旅行統計調査](docs/accommodation/index.md)に収録範囲と検査条件を記載しています。

毎月勤労統計調査は、e-Stat のデータベースの更新が止まっているので、日次 Apply が長期時系列表の CSV 2本（実数、指数・伸び率）を取得します。
知らないコードや見出しがあるとき、月の抜けがあるとき、最新の月が4か月より遅れたときは止まります（`pipelines/monthly_labor.py`）。

## 更新された表だけを取り直す統計表（小地域・1km メッシュ）

国勢調査の小地域統計と 1km メッシュ統計（`main.py` の 8・9）は、都道府県や 1 次メッシュごとに
600 表あまりあり、全部を取ると 110 分かかります。毎日の Sync は、getStatsList が返す表ごとの
更新日を `_source.loaded_stats_tables` に記録した値と比べ、更新日が変わった表とまだ取り込んで
いない表だけを取得します（`pipelines/loaded_tables.py`）。記録はロードが成功したあとに書くので、
途中で落ちた表は次の Sync で取り直されます。更新日は日付単位で、同じ日に 2 回直された表を見落とすことがあるので、
毎月 1 日（UTC）の Sync は記録を見ずに全表を取り直します。全部を取り直したいときは、その表の行を
`loaded_stats_tables` から消します。

作物統計（`main.py` の 21、1,425 表）も同じ考え方で、getStatsData の応答を表ごとに更新日と一緒に
`_source.crop_responses` に置き、更新日が変わった表と新しい表だけを取得します。整形は毎回すべての
表の応答から作り直します。毎月 1 日は置いた応答を使わずに全表を取り直します。

令和7年国勢調査の小地域集計（`pipelines/census_small_area_2025.py`）は統計表データベースに無いので、e-Stat の
ファイル一覧から都道府県ごとの CSV を取り込みます。一覧のファイル ID か公開（更新）日が変わった都道府県だけを
取り直します。一覧に 47 都道府県がそろわないときは止まります。

## 手元で1回だけ取り込む統計表（local_tables.yml）

数年に1度しか出ない統計は、毎日の更新（CI）で e-Stat から取り直しません。Sync の時間を
食うためです。`local_tables.yml` に載せた表は手元で1回だけ取得・公開し、CI は公開済みの
元表を読んでビルドするだけです。

```bash
# 1. e-Stat から取得して data/local/<グループ>/ に保存する
uv run --env-file .env python load_local.py fetch census_2025
# 2. CI の Sync が走っていないときに、ロードして対象のモデルだけビルドし、公開する
uv lock --upgrade-package fdl-cli && uv sync
FDL_TOKEN=... scripts/build.sh --env-file .env python load_local.py load census_2025
```

`local_tables.yml` の `updated_date` は取り込んだときの e-Stat の更新日です。毎週
Check updates のワークフローが e-Stat の更新日と比べ、変わっていたら issue を立てます。
住民基本台帳人口移動報告の参考表のように大きな表をまとめて確認するときは、グループに
`list_stats_code` で政府統計コードを指定します。`getStatsList` の全期間の一覧で
統計表 ID ごとに更新日を照合し、一覧に ID または更新日がない表は `getStatsData` で確認します。

表に `watch: false` を付けると見張りから外れます。毎期更新される統計表の過去の期だけを取る表
（`api_params` の `cdTimeTo` で期を絞った corporate_finance_history）に使います。この表の境目は
tables.yml の `initial_time` と接しているので、動かすときは両方を一緒に直します。
取り込み直すときは `updated_date` を直してから 1 と 2 を回します（fetch は食い違うと止まります）。

表を足すときは `local_tables.yml` にグループ（`tables` と、ロード後にビルドする `dbt_select`）を
書き、`models/*/raw/_sources.yml` に元表を足します。分類の並び順にしか入っていない情報
（医療施設調査の二次医療圏と市区町村の所属など）を読むグループは `class_order: true` を付けます。
fetch が分類軸ごとの並び順を `<軸>_order` 列（cat01_order など）として残します。

普通貿易統計の品別国別表（trade グループ）は、過去の年だけを手元で取り込み、新しい年は CI の
Sync が毎日取り直します。境目は `catalog_filter.through_year` です。Check updates も through_year
までの年のファイルだけを見張ります。境目を進めるときは、through_year と catalog_modified_date・
各表の updated_date を直し、`fetch trade` と `load trade` を回してから PR にします。先に境目だけを
進めると、その年が手元の分にも CI の分にも入らなくなります。

統計表データベース（API）に無く、ファイル（Excel）でだけ配られる統計は、グループに `fetcher` と
`stats_code` を書きます。fetch は `pipelines/<fetcher>.py` の `fetch_local` に取得を任せ、
Check updates は表の更新日の代わりに、その政府統計コードのファイルの最終更新日（`catalog_modified_date`）を比べます。

市区町村コードと名前の履歴（municipality_history グループ、`code.municipality_names`）は、e-Stat の
「市区町村を探す」の画面からダウンロードします。1970年4月1日と廃置分合等の施行日ごとに市区町村コードの一覧を
取るので、取得に 30 分ほどかかります。`catalog_modified_date` には廃置分合等の一覧の最新の施行日を書き、
Check updates はこれと比べます。

中間年経済構造統計（試算値）（business_register グループ、`business_register.trial_establishments_by_city_and_industry_annual`）は、
総務省統計局のページで Excel が配られます。年ごとの Excel の URL は `scripts/business_register_catalog.py` が
公表ページから読みます。`catalog_modified_date` には Excel の Last-Modified（日本時間の日付）の最も新しいものを書き、
Check updates はこれと比べます。新しい年次フレームの公表ページが増えたときも、この日付が進みます。

令和6年経済センサス‐基礎調査の参考表（economic_census_2024 グループ、`economic_census.establishments_by_industry_and_city_2024`）は、
e-Stat のファイル（Excel）で配られる 1 回だけの調査です。Check updates では見張りません。`local_tables.yml` の
`sha256` と違うファイルが返ると fetch が止まります。

1 回だけの調査を統計表ファイル（Excel）か統計GIS の小地域の CSV から取るグループは、`fetcher: cross_table` を使います。
読むファイルの統計表 ID・SHA-256・見出しの行・地域や男女の列を `local_tables.yml` の表ごとに書くと、`pipelines/cross_table.py` が
「地域や男女などの見出し × 項目 × 値」の行にします。economic_census_small_area・employment_structure_income・census_workplace・
time_use_participation の 4 グループが使っています。Check updates では見張りません。Excel の SHA-256 が違うと fetch が止まります。

平成27年国勢調査の町丁・字等の境界（census_boundary_2015 グループ、`boundary.small_area_boundary_parts_2015`）は、統計GIS の
GML を47都道府県分取ります。途中で止まっても、もう一度 fetch を実行すると残りだけを取ります。Check updates では見張りません。

### 在留外国人統計

`foreign_residents` の週次監視と取得は、[e-Statの配布一覧](https://www.e-stat.go.jp/stat-search/files?toukei=00250012&layout=dataset)
のT1を、半期ごとの配布IDと公開・更新日で照合します。新しい期を追加するときは
`through_period` を進め、既存の期を残して `periods` に新しい期を足します。追加・訂正では
T1の配布ID・公開（更新）日・SHA-256・明細行数と、同じ半期の第1表（01-1）の総数を確認します。
`catalog_modified_date` と各表の `updated_date` は `published_on` の最大日付にそろえます。

`uv run python load_local.py fetch foreign_residents` はAPIキー不要です。
一覧と設定が一致してから、保全指定のない各期を毎回ダウンロードしてSHA-256を照合します。
一覧のIDと日付が変わらない配布内容の差し替えは、週次監視では検出できません。
保全指定のない期は、次のダウンロード時にSHA-256で検出します。
配布終了などで取り直せない期は、既存カタログに取り込み済みの場合に `archived: true` を付けます。
ロード前に作業カタログでその期の明細・人数・出典を照合します。初回ロードには各期の元ファイルが必要です。
保全した期が再配布されて配布IDか更新日が変わったら、保全指定を外して訂正を取り込みます。

## 週次の更新確認で一時的な失敗を読み直す

リポジトリの Actions 変数 `ESTAT_CHECK_RECOVERY` を `enabled` にすると、main での定期実行の初回だけ、更新確認の getStatsData・getDataCatalog・getStatsList をページ単位で読み直します。変数の削除で次回から停止します。手動実行と再実行では動きません。

- 応答待ちの時間切れ、接続の切断、本文の途中切れ、HTTP 429・500・502・503・504 を対象にします。リクエスト内容は変えず、1ページにつき1回、各ジョブで最大2ページです。読み直しの通信タイムアウトは30秒です。
- 待機は通常5〜8秒、429では30〜33秒です。Retry-After があればその間隔を優先し、60秒を超えるか解釈できない場合は再試行しません。スクリプト開始から既存表15分、新規表7分の枠に待機と再試行が収まらない場合も見送ります。429・503で再試行できない場合は同じジョブでの残りのAPI確認を保留します。
- 解析、通知、データ更新、ジョブの再起動は再試行しません。変更を検出した場合の通常の通知は従来どおりです。読み直し後に対象をすべて確認し、通常の処理が終了すると、そのジョブの Recovered e-Stat read ステップが実行されます。どれかが未確認なら失敗が残ります。

検証は `uv run --no-project --with pyyaml python -m unittest discover -s tests -p 'test_check*.py'` で行えます。通信と通知はテスト用に置き換えます。
