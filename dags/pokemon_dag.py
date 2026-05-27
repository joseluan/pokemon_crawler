from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from services.database import create_tables
from crawler.download.bulbapedia_download import CrawlerPokemon
from services.raw_storage_service import RawStorageService
from repositories.link_repository import LinkRepository
from repositories.pokemon_repository import PokemonRepository
from crawler.preprocesamento.bulbapedia_parser import BulbapediaPokemonParser, Pokemon, Ability    

default_args = {
    "owner": "airflow",
    "retries": 3,
    "retry_delay": timedelta(minutes=5)
}


# =====================================================
# TASK 1
# FETCH LINK
# =====================================================

def fetch_link(**context):

    create_tables()

    repo = LinkRepository()

    link = repo.fetch_pending()

    if not link:
        return

    context["ti"].xcom_push(
        key="pokemon_link",
        value=link
    )

    print(link)


# =====================================================
# TASK 2
# DOWNLOAD
# =====================================================

def download_html(**context):

    link = context["ti"].xcom_pull(
        key="pokemon_link"
    )

    if not link:
        return

    service = CrawlerPokemon()

    html = service.get_page(
        link["url"]
    )

    context["ti"].xcom_push(
        key="raw_html",
        value=html
    )


# =====================================================
# TASK 3
# SAVE RAW
# =====================================================

def save_raw_html(**context):

    link = context["ti"].xcom_pull(
        key="pokemon_link"
    )

    html = context["ti"].xcom_pull(
        key="raw_html"
    )

    if not link or not html:
        return

    storage = RawStorageService()

    path = storage.save(
        link["id"],
        html
    )

    context["ti"].xcom_push(
        key="raw_path",
        value=path
    )

    print(path)


# =====================================================
# TASK 4
# PREPROCESS
# =====================================================

def preprocess_pokemon(**context):

    html = context["ti"].xcom_pull(
        key="raw_html"
    )

    if not html:
        return

    parser = BulbapediaPokemonParser(html)

    pokemon = parser.parse()

    context["ti"].xcom_push(
        key="pokemon_data",
        value=pokemon.__dict__
    )

    print(pokemon.name)


# =====================================================
# TASK 5
# SAVE DATABASE
# =====================================================

def save_database(**context):

    data = context["ti"].xcom_pull(
        key="pokemon_data"
    )

    link = context["ti"].xcom_pull(
        key="pokemon_link"
    )

    if not data:
        return    

    pokemon = Pokemon(
        national_number=data["national_number"],
        name=data["name"],
        category=data["category"],
        image_url=data["image_url"],
        types=data["types"],
        abilities=[
            Ability(**a)
            for a in data["abilities"]
        ]
    )

    repo = PokemonRepository()

    repo.save(pokemon)

    LinkRepository().mark_processed(
        link["id"]
    )

    print(f"[DB] {pokemon.name}")


# =====================================================
# DAG
# =====================================================

with DAG(
    dag_id="pokemon_processor",
    start_date=datetime(2025, 1, 1),
    schedule="*/10 * * * *",
    catchup=False,
    default_args=default_args,
    max_active_runs=1
) as dag:

    fetch_task = PythonOperator(
        task_id="fetch_link",
        python_callable=fetch_link
    )

    download_task = PythonOperator(
        task_id="download_html",
        python_callable=download_html
    )

    raw_task = PythonOperator(
        task_id="save_raw_html",
        python_callable=save_raw_html
    )

    preprocess_task = PythonOperator(
        task_id="preprocess_pokemon",
        python_callable=preprocess_pokemon
    )

    save_task = PythonOperator(
        task_id="save_database",
        python_callable=save_database
    )

    (
        fetch_task
        >> download_task
        >> raw_task
        >> preprocess_task
        >> save_task
    )