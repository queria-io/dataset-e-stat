SELECT source_url, page_url, sha256, bytes, media_type, retrieved_at, etag, last_modified
FROM {{ ref('stg_cancer_registry_source_file') }}
ORDER BY retrieved_at, source_url
