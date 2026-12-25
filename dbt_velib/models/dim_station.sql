-- Une ligne par station Vélib
SELECT
    station_id,
    TRIM(nom) AS nom,
    latitude,
    longitude,
    capacite
FROM {{ source('brut', 'stations_info_brut') }}
