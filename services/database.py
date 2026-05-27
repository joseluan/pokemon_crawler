# db.py

import sqlite3

DB_PATH = "/opt/airflow/data/pokemon.db"


def get_connection():

    return sqlite3.connect(DB_PATH)


def create_tables():

    conn = get_connection()

    cursor = conn.cursor()

    # =====================================================
    # LINKS
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pokemon_links (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            url TEXT NOT NULL UNIQUE,

            name TEXT,

            discovered_at DATETIME DEFAULT CURRENT_TIMESTAMP,

            processed INTEGER DEFAULT 0,

            processing INTEGER DEFAULT 0,

            failed INTEGER DEFAULT 0
        )
    """)

    # =====================================================
    # POKEMONS
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pokemons (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            national_number INTEGER,

            name TEXT,

            category TEXT,

            image_url TEXT,

            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # =====================================================
    # TYPES
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pokemon_types (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            pokemon_id INTEGER,

            type_name TEXT,

            FOREIGN KEY(pokemon_id)
            REFERENCES pokemons(id)
        )
    """)

    # =====================================================
    # ABILITIES
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pokemon_abilities (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            pokemon_id INTEGER,

            ability_name TEXT,

            is_hidden INTEGER DEFAULT 0,

            FOREIGN KEY(pokemon_id)
            REFERENCES pokemons(id)
        )
    """)

    # =====================================================
    # INDEXES
    # =====================================================

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_pokemon_links_url
        ON pokemon_links(url)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_pokemon_links_processed
        ON pokemon_links(processed)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_pokemon_name
        ON pokemons(name)
    """)

    conn.commit()

    conn.close()