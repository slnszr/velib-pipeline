import requests
from psycopg2.extras import execute_values

from load import connexion

URL = "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/station_information.json"


# Cette fonction récupère le nom, la position et la capacité des stations
def get_infos():
    reponse = requests.get(URL, timeout=30)
    reponse.raise_for_status()

    return reponse.json()["data"]["stations"]


# Cette fonction crée la table des informations
def creer_table_info(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stations_info_brut (
            station_id BIGINT PRIMARY KEY,
            nom TEXT,
            latitude DOUBLE PRECISION,
            longitude DOUBLE PRECISION,
            capacite INT
        )
    """)


# Cette fonction ajoute les stations, ou les met à jour si elles existent déjà
def enregistrer_infos(cur, stations):
    lignes = [(s["station_id"], s["name"], s["lat"], s["lon"], s["capacity"]) for s in stations]

    execute_values(cur, """
        INSERT INTO stations_info_brut VALUES %s
        ON CONFLICT (station_id) DO UPDATE SET
            nom = EXCLUDED.nom,
            latitude = EXCLUDED.latitude,
            longitude = EXCLUDED.longitude,
            capacite = EXCLUDED.capacite
    """, lignes)


if __name__ == "__main__":
    stations = get_infos()

    conn = connexion()
    with conn:
        with conn.cursor() as cur:
            creer_table_info(cur)
            enregistrer_infos(cur, stations)
    conn.close()

    print("Stations enregistrées :", len(stations))
