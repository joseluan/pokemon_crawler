from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from services.database import create_tables, get_connection


BASE_URL = "https://bulbapedia.bulbagarden.net"

START_URL = (
    "https://bulbapedia.bulbagarden.net/wiki/"
    "Bulbasaur_(Pok%C3%A9mon)"
)


default_args = {
    "owner": "airflow",
    "retries": 3,
    "retry_delay": timedelta(minutes=5)
}


def crawl_links():

    create_tables()

    conn = get_connection()

    cursor = conn.cursor()

    session = requests.Session()

    response = session.get(START_URL)

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    links = soup.select("a[href]")

    for link in links:

        href = link.get("href")

        if not href:
            continue

        if "_(Pok%C3%A9mon)" not in href:
            continue

        if ":" in href:
            continue

        full_url = urljoin(BASE_URL, href)

        name = (
            href.split("/wiki/")[-1].replace("_(Pok%C3%A9mon)", "").replace("_", " ")
        )

        cursor.execute("""
            INSERT OR IGNORE INTO pokemon_links (
                url,
                name
            )
            VALUES (?, ?)
        """, (full_url, name))

    conn.commit()

    conn.close()


with DAG(
    dag_id="buscar_pokemons",
    start_date=datetime(2025, 1, 1),
    schedule="@hourly",
    catchup=False,
    default_args=default_args
) as dag:

    crawl_task = PythonOperator(
        task_id="crawl_links",
        python_callable=crawl_links
    )