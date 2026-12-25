{# 人口動態統計 確定数 死亡下巻 第1-2表 死亡数，死因（死因基本分類）・性別 (0003411695〜0003411698)。
   cat01=性別 (00110 男、00120 女。総数は無い)、cat02=死因基本分類。
   死因の総数の行は4表のどれにもあり、同じ値が入る。 #}
{% for part in ['a_e', 'f_n', 'o_t', 'v_y_u'] %}
SELECT '{{ part }}' AS part, cat01, cat02, time, value, cat02_metadata
FROM {{ source('estat_source', 'vital_statistics_deaths_icd10_' ~ part) }}
{% if not loop.last %}UNION ALL{% endif %}
{% endfor %}
