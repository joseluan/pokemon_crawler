"""
Armazenamento em SQLite com schema normalizado.
Evita duplicatas via INSERT OR REPLACE.
"""

from __future__ import annotations

import json
import logging
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

log = logging.getLogger(__name__)

# Schema DDL
SCHEMA = """
CREATE TABLE IF NOT EXISTS pokemon (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    NOT NULL UNIQUE,
    national_dex    INTEGER,
    category        TEXT,
    image_path      TEXT,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS pokemon_types (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    pokemon_id  INTEGER NOT NULL REFERENCES pokemon(id) ON DELETE CASCADE,
    type_name   TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS base_stats (
    pokemon_id  INTEGER PRIMARY KEY REFERENCES pokemon(id) ON DELETE CASCADE,
    hp          INTEGER,
    attack      INTEGER,
    defense     INTEGER,
    sp_atk      INTEGER,
    sp_def      INTEGER,
    speed       INTEGER
);

CREATE TABLE IF NOT EXISTS evolutions (
    pokemon_id  INTEGER PRIMARY KEY REFERENCES pokemon(id) ON DELETE CASCADE,
    predecessor TEXT,
    successor   TEXT
);

CREATE TABLE IF NOT EXISTS abilities (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    pokemon_id  INTEGER NOT NULL REFERENCES pokemon(id) ON DELETE CASCADE,
    name        TEXT    NOT NULL,
    is_hidden   BOOLEAN NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_pokemon_name ON pokemon(name);
CREATE INDEX IF NOT EXISTS idx_abilities_pokemon ON abilities(pokemon_id);
"""


class SqliteStore:
    """Persiste dados de Pokémon em SQLite com schema normalizado."""

    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA)
        log.info("SQLite schema initialized: %s", self.db_path)

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection, None, None]:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")  # Melhor concorrência
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def save(self, records: list[dict]) -> None:
        """Insere ou atualiza todos os registros fornecidos."""
        saved = 0
        errors = 0

        for record in records:
            try:
                self._upsert_pokemon(record)
                saved += 1
            except Exception as exc:
                log.error("Failed to save %s: %s", record.get("name"), exc)
                errors += 1

        log.info("SQLite: saved %d records, %d errors", saved, errors)

    def _upsert_pokemon(self, data: dict) -> None:
        """Insere ou substitui um Pokémon e seus dados relacionados."""
        with self._connect() as conn:
            # Pokemon principal
            conn.execute(
                """
                INSERT INTO pokemon (name, national_dex, category, image_path)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    national_dex = excluded.national_dex,
                    category     = excluded.category,
                    image_path   = excluded.image_path
                """,
                (
                    data.get("name"),
                    data.get("national_dex_number"),
                    data.get("category"),
                    data.get("image_path"),
                ),
            )

            pokemon_id = conn.execute(
                "SELECT id FROM pokemon WHERE name = ?", (data.get("name"),)
            ).fetchone()["id"]

            # Tipos (remove antigos e reinsere)
            conn.execute("DELETE FROM pokemon_types WHERE pokemon_id = ?", (pokemon_id,))
            for type_name in data.get("types", []):
                conn.execute(
                    "INSERT INTO pokemon_types (pokemon_id, type_name) VALUES (?, ?)",
                    (pokemon_id, type_name),
                )

            # Base Stats
            stats = data.get("base_stats", {})
            conn.execute(
                """
                INSERT INTO base_stats (pokemon_id, hp, attack, defense, sp_atk, sp_def, speed)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(pokemon_id) DO UPDATE SET
                    hp      = excluded.hp,
                    attack  = excluded.attack,
                    defense = excluded.defense,
                    sp_atk  = excluded.sp_atk,
                    sp_def  = excluded.sp_def,
                    speed   = excluded.speed
                """,
                (
                    pokemon_id,
                    stats.get("hp"),
                    stats.get("attack"),
                    stats.get("defense"),
                    stats.get("sp_atk"),
                    stats.get("sp_def"),
                    stats.get("speed"),
                ),
            )

            # Evoluções
            evos = data.get("evolutions", {})
            conn.execute(
                """
                INSERT INTO evolutions (pokemon_id, predecessor, successor)
                VALUES (?, ?, ?)
                ON CONFLICT(pokemon_id) DO UPDATE SET
                    predecessor = excluded.predecessor,
                    successor   = excluded.successor
                """,
                (pokemon_id, evos.get("predecessor"), evos.get("successor")),
            )

            # Habilidades
            conn.execute("DELETE FROM abilities WHERE pokemon_id = ?", (pokemon_id,))
            for ability in data.get("abilities", []):
                conn.execute(
                    "INSERT INTO abilities (pokemon_id, name, is_hidden) VALUES (?, ?, ?)",
                    (pokemon_id, ability.get("name"), int(ability.get("is_hidden", False))),
                )
