import csv
import gzip
import os
import sys

from extract import get_stations
from load import preparer


# Cette fonction écrit une collecte dans un fichier CSV compressé
def ecrire(lignes, dossier):
    date = lignes[0][4]
    chemin = os.path.join(dossier, date.strftime("%Y-%m-%d"), date.strftime("%H%M%S") + ".csv.gz")
    os.makedirs(os.path.dirname(chemin), exist_ok=True)

    with gzip.open(chemin, "wt", newline="") as f:
        csv.writer(f).writerows(lignes)

    return chemin


if __name__ == "__main__":
    lignes = preparer(get_stations())
    print("Fichier créé :", ecrire(lignes, sys.argv[1]))
