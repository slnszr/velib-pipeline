# Pipeline de données Vélib'

Quelles stations Vélib' sont souvent vides, et à quelle heure ? Pour répondre à cette question, ce projet enregistre chaque heure l'état de toutes les stations (environ 1 500).

![Tableau de bord](docs/dashboard.png)

## Architecture

```mermaid
flowchart LR
    A[API Vélib'] --> B[Python]
    B --> C[(PostgreSQL<br/>données brutes)]
    C --> D[dbt<br/>schéma en étoile + tests]
    D --> E[Streamlit]
    F[Airflow, chaque heure] -.-> B
    F -.-> D
```

## Les tables

| Table | Contenu |
|---|---|
| `fait_disponibilite` | vélos, places libres et état de service, par station et par collecte |
| `dim_station` | nom, position et capacité de la station |
| `dim_temps` | jour, heure et week-end (heure de Paris) |

dbt lance 10 tests de qualité à chaque exécution : valeurs manquantes, doublons et liens entre les tables.

## Lancer le projet

Il faut Docker et Python 3.9 ou plus.

```bash
docker compose up -d
```

Airflow est disponible sur http://localhost:8080. Le DAG `velib_horaire` démarre tout seul.

Pour le tableau de bord :

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Limites

L'API donne seulement la situation actuelle. Si la machine est éteinte, les heures manquées ne peuvent pas être récupérées.

## Source

Données ouvertes Vélib' Métropole (Licence Ouverte / Etalab)
