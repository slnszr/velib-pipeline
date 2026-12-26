from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROJET = "/opt/airflow/projet"
VENV = "/home/airflow/venv_projet/bin"

# Ce DAG lance toute la chaîne une fois par heure
with DAG(
    dag_id="velib_horaire",
    schedule="0 * * * *",
    start_date=datetime(2026, 12, 25),
    catchup=False,
    max_active_runs=1,
    is_paused_upon_creation=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
) as dag:

    # On met à jour les noms des stations
    charger_infos = BashOperator(
        task_id="charger_infos",
        bash_command=f"cd {PROJET} && {VENV}/python load_info.py",
    )

    # On enregistre le nombre de vélos par station
    charger_disponibilites = BashOperator(
        task_id="charger_disponibilites",
        bash_command=f"cd {PROJET} && {VENV}/python load.py",
    )

    # dbt construit le schéma en étoile et lance les tests
    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"cd {PROJET}/dbt_velib && {VENV}/dbt build",
    )

    charger_infos >> charger_disponibilites >> dbt_build
