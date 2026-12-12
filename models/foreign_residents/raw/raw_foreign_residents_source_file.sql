{% if local_source_loaded('foreign_residents_source_file') %}
SELECT url, page_url, sha256, bytes, media_type, retrieved_at, etag, last_modified
FROM {{ source('estat_source', 'foreign_residents_source_file') }}
{% else %}
SELECT
    NULL::VARCHAR AS url, NULL::VARCHAR AS page_url, NULL::VARCHAR AS sha256,
    NULL::BIGINT AS bytes, NULL::VARCHAR AS media_type, NULL::VARCHAR AS retrieved_at,
    NULL::VARCHAR AS etag, NULL::VARCHAR AS last_modified
WHERE FALSE
{% endif %}
