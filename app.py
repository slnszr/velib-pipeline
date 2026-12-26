import pandas as pd
import streamlit as st

from load import connexion


# Cette fonction lance une requête SQL et renvoie un tableau
@st.cache_data(ttl=300)
def lire(requete):
    conn = connexion()
    with conn.cursor() as cur:
        cur.execute(requete)
        colonnes = [c[0] for c in cur.description]
        tableau = pd.DataFrame(cur.fetchall(), columns=colonnes)
    conn.close()

    return tableau


# Cette fonction choisit la couleur d'une station sur la carte
def couleur(station):
    if not station["en_service"]:
        return "#888888"

    velos = station["velos_total"]
    if velos == 0:
        return "#d62728"
    if velos <= 3:
        return "#ff9f1c"
    return "#2a9d5c"


st.set_page_config(page_title="Vélib'", layout="wide")
st.title("Disponibilité des stations Vélib'")

# La situation à la dernière collecte
actuel = lire("""
    SELECT s.nom, s.latitude, s.longitude, s.capacite, f.velos_total, f.velos_electriques, f.en_service
    FROM entrepot.fait_disponibilite f
    JOIN entrepot.dim_station s ON s.station_id = f.station_id
    WHERE f.temps_id = (SELECT MAX(temps_id) FROM entrepot.dim_temps)
""")

# Le total des vélos pour chaque collecte
evolution = lire("""
    SELECT temps_id AT TIME ZONE 'Europe/Paris' AS heure_paris, SUM(velos_total)::INT AS velos
    FROM entrepot.fait_disponibilite
    GROUP BY temps_id
    ORDER BY temps_id
""")

# Les stations qui sont le plus souvent vides
vides = lire("""
    SELECT s.nom AS station, s.capacite,
           ROUND(100.0 * AVG(CASE WHEN f.velos_total = 0 THEN 1 ELSE 0 END), 1)::FLOAT AS pourcentage_vide
    FROM entrepot.fait_disponibilite f
    JOIN entrepot.dim_station s ON s.station_id = f.station_id
    WHERE f.en_service
    GROUP BY s.station_id, s.nom, s.capacite
    HAVING SUM(CASE WHEN f.velos_total = 0 THEN 1 ELSE 0 END) > 0
    ORDER BY pourcentage_vide DESC, s.capacite DESC
    LIMIT 10
""")

derniere = evolution["heure_paris"].iloc[-1]
st.caption(f"Dernière collecte : {derniere:%d/%m/%Y à %H:%M} (heure de Paris), {len(evolution)} collectes au total")

actives = actuel[actuel["en_service"] == True]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Stations", len(actuel))
col2.metric("Vélos disponibles", int(actuel["velos_total"].sum()))
col3.metric("Stations vides", int((actives["velos_total"] == 0).sum()))
col4.metric("Stations hors service", len(actuel) - len(actives))

st.subheader("Carte des stations")
st.caption("Rouge : aucun vélo. Orange : 1 à 3 vélos. Vert : 4 vélos ou plus. Gris : hors service.")
actuel["couleur"] = actuel.apply(couleur, axis=1)
st.map(actuel, latitude="latitude", longitude="longitude", color="couleur", size=40)

gauche, droite = st.columns(2)

with gauche:
    st.subheader("Vélos disponibles dans le temps")
    st.line_chart(evolution, x="heure_paris", y="velos")

with droite:
    st.subheader("Stations les plus souvent vides")
    st.dataframe(vides, hide_index=True)
