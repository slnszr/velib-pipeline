import os
from datetime import datetime, timezone

import psycopg2
from psycopg2.extras import execute_values

from extract import get_stations


# Cette fonction ouvre la connexion avec PostgreSQL
def connexion():
    return psycopg2.connect(host=os.getenv("DB_HOST", "localhost"), port=5432, dbname="velib", user="velib", password="velib")


# Cette fonction crée la table si elle n'existe pas encore
def creer_table(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stations_brut (
            station_id BIGINT,
            velos_mecaniques INT,
            velos_electriques INT,
            places_libres INT,
            collecte_le TIMESTAMPTZ,
            PRIMARY KEY (station_id, collecte_le)
        )
    """)

    # Cette colonne a été ajoutée après les premières collectes
    cur.execute("ALTER TABLE stations_brut ADD COLUMN IF NOT EXISTS en_service BOOLEAN")


# Cette fonction prépare une ligne pour chaque station
def preparer(stations):
    maintenant = datetime.now(timezone.utc)
    lignes = []

    for s in stations:
        types = {}
        for t in s["num_bikes_available_types"]:
            types.update(t)

        # Une station est en service si elle est installée et si on peut louer un vélo
        en_service = s["is_installed"] == 1 and s["is_renting"] == 1

        lignes.append((s["station_id"], types.get("mechanical", 0), types.get("ebike", 0), s["num_docks_available"], maintenant, en_service))

    return lignes


# Cette fonction enregistre les lignes dans la table
def enregistrer(cur, lignes):
    execute_values(cur, """
        INSERT INTO stations_brut
            (station_id, velos_mecaniques, velos_electriques, places_libres, collecte_le, en_service)
        VALUES %s
    """, lignes)


if __name__ == "__main__":
    lignes = preparer(get_stations())

    conn = connexion()
    with conn:
        with conn.cursor() as cur:
            creer_table(cur)
            enregistrer(cur, lignes)
    conn.close()

    print("Lignes enregistrées :", len(lignes))
