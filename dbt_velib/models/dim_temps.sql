-- Une ligne par collecte, avec l'heure de Paris
WITH collectes AS (
    SELECT DISTINCT
        collecte_le,
        collecte_le AT TIME ZONE 'Europe/Paris' AS heure_paris
    FROM {{ source('brut', 'stations_brut') }}
)

SELECT
    collecte_le AS temps_id,
    heure_paris::DATE AS jour,
    EXTRACT(HOUR FROM heure_paris)::INT AS heure,
    EXTRACT(ISODOW FROM heure_paris)::INT AS jour_semaine,
    EXTRACT(ISODOW FROM heure_paris) IN (6, 7) AS est_weekend
FROM collectes
