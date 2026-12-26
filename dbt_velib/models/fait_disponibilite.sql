-- Une ligne par station et par collecte
SELECT
    station_id,
    collecte_le AS temps_id,
    velos_mecaniques,
    velos_electriques,
    velos_mecaniques + velos_electriques AS velos_total,
    places_libres,
    en_service
FROM {{ source('brut', 'stations_brut') }}
