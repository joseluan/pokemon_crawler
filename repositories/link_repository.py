from services.database import get_connection


class LinkRepository:

    def fetch_pending(self):

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, url
            FROM pokemon_links
            WHERE processed = 0
            AND processing = 0
            LIMIT 1
        """)

        row = cursor.fetchone()

        if not row:
            return None

        cursor.execute("""
            UPDATE pokemon_links
            SET processing = 1
            WHERE id = ?
        """, (row[0],))

        conn.commit()

        conn.close()

        return {
            "id": row[0],
            "url": row[1]
        }

    def mark_processed(self, link_id):

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute("""
            UPDATE pokemon_links
            SET processed = 1,
                processing = 0
            WHERE id = ?
        """, (link_id,))

        conn.commit()

        conn.close()