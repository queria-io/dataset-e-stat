{% macro accommodation_coverage_guard() %}
  {% if execute and load_relation(this) is not none %}
    -- 前回分が欠けた場合と、年確定が速報へ戻る場合は公開テーブルの更新を止める。
    WITH current_months AS (
        SELECT DISTINCT month, release_status
        FROM read_parquet('data/accommodation/prefecture_monthly.parquet')
    ), missing AS (
        SELECT DISTINCT previous.month
        FROM {{ this }} AS previous
        LEFT JOIN current_months AS incoming
          ON previous.month = incoming.month
          AND (previous.release_status <> 'final' OR incoming.release_status = 'final')
        WHERE incoming.month IS NULL
    )
    SELECT CASE
        WHEN COUNT(*) > 0 THEN error(
            '宿泊旅行統計調査の取得一覧で前回の調査月・公表区分が欠落: '
            || string_agg(CAST(month AS VARCHAR), ', ' ORDER BY month)
        )
        ELSE TRUE
    END
    FROM missing
  {% endif %}
{% endmacro %}
