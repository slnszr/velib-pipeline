import requests

URL = "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/station_status.json"


# Cette fonction récupère les données de toutes les stations Vélib
def get_stations():
    reponse = requests.get(URL, timeout=30)
    reponse.raise_for_status()

    return reponse.json()["data"]["stations"]


# Cette fonction affiche les 5 premières stations
def afficher(stations):
    print("Nombre de stations :", len(stations))

    for s in stations[:5]:
        print(s["station_id"], "- vélos :", s["num_bikes_available"], "- places :", s["num_docks_available"])


if __name__ == "__main__":
    stations = get_stations()
    afficher(stations)
