from services.database import get_connection


class PokemonRepository:

    def save(self, pokemon):

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO pokemons (
                national_number,
                name,
                category,
                image_url
            )
            VALUES (?, ?, ?, ?)
        """, (
            pokemon.national_number,
            pokemon.name,
            pokemon.category,
            pokemon.image_url
        ))

        pokemon_id = cursor.lastrowid

        for type_name in pokemon.types:

            cursor.execute("""
                INSERT INTO pokemon_types (
                    pokemon_id,
                    type_name
                )
                VALUES (?, ?)
            """, (
                pokemon_id,
                type_name
            ))

        for ability in pokemon.abilities:

            cursor.execute("""
                INSERT INTO pokemon_abilities (
                    pokemon_id,
                    ability_name,
                    is_hidden
                )
                VALUES (?, ?, ?)
            """, (
                pokemon_id,
                ability.name,
                int(ability.hidden)
            ))

        conn.commit()

        conn.close()