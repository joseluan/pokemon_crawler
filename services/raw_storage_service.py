import os


RAW_PATH = "/opt/airflow/data/raw"


class RawStorageService:

    def __init__(self):

        os.makedirs(
            RAW_PATH,
            exist_ok=True
        )

    def save(
        self,
        pokemon_id: int,
        html: str
    ) -> str:

        path = os.path.join(
            RAW_PATH,
            f"{pokemon_id}.html"
        )

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(html)

        return path