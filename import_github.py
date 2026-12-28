import csv
import gzip
import io
import tarfile
from datetime import datetime

import requests

from load import connexion, creer_table, enregistrer

URL = "https://codeload.github.com/slnszr/velib-pipeline/tar.gz/refs/heads/donnees"


# Cette fonction télécharge les fichiers et renvoie les lignes de chaque collecte
def lire_fichiers():
    reponse = requests.get(URL, timeout=120)
    reponse.raise_for_status()

    archive = tarfile.open(fileobj=io.BytesIO(reponse.content))
    for membre in archive:
        if membre.name.endswith(".csv.gz"):
            texte = gzip.decompress(archive.extractfile(membre).read()).decode()
            yield list(csv.reader(io.StringIO(texte)))


# Cette fonction renvoie les collectes qui sont déjà dans la base
def collectes_connues(cur):
    cur.execute("SELECT DISTINCT collecte_le FROM stations_brut")
    return {ligne[0] for ligne in cur.fetchall()}


if __name__ == "__main__":
    nouvelles = 0

    conn = connexion()
    with conn:
        with conn.cursor() as cur:
            creer_table(cur)
            connues = collectes_connues(cur)

            # On ajoute seulement les collectes que la base ne connaît pas
            for lignes in lire_fichiers():
                if datetime.fromisoformat(lignes[0][4]) not in connues:
                    enregistrer(cur, lignes)
                    nouvelles += 1
    conn.close()

    print("Nouvelles collectes ajoutées :", nouvelles)
