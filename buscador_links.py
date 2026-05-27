import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from collections import deque
import time


BASE_URL = "https://bulbapedia.bulbagarden.net"

START_URL = (
    "https://bulbapedia.bulbagarden.net/wiki/"
    "Bulbasaur_(Pok%C3%A9mon)"
)

OUTPUT_FILE = "pokemons.json"


class PokemonCrawler:

    def __init__(self):

        self.visited = set()

        self.pokemon_links = set()

        self.queue = deque()

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64)"
            )
        })

    # =====================================================
    # START
    # =====================================================

    def run(self, max_pages=50):

        self.queue.append(START_URL)

        while self.queue and len(self.visited) < max_pages:

            url = self.queue.popleft()

            if url in self.visited:
                continue

            self.crawl(url)

            time.sleep(1)

        self.save_json()

    # =====================================================
    # CRAWL
    # =====================================================

    def crawl(self, url):

        print(f"[+] Visitando: {url}")

        self.visited.add(url)

        try:

            response = self.session.get(
                url,
                timeout=15
            )

            response.raise_for_status()

        except Exception as ex:

            print(f"[ERRO] {url} -> {ex}")

            return

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        self.extract_pokemon_links(soup)

    # =====================================================
    # EXTRACT LINKS
    # =====================================================

    def extract_pokemon_links(self, soup):

        links = soup.select("a[href]")

        for link in links:

            href = link.get("href")

            if not href:
                continue

            if not self.is_pokemon_link(href):
                continue

            full_url = urljoin(BASE_URL, href)

            if full_url not in self.pokemon_links:

                self.pokemon_links.add(full_url)

                self.queue.append(full_url)

                print(f"    [+] Pokémon encontrado: {full_url}")

    # =====================================================
    # FILTER
    # =====================================================

    def is_pokemon_link(self, href):

        if not href.startswith("/wiki/"):
            return False

        blacklist = [
            ":",
            "Category",
            "File",
            "User",
            "Help",
            "Template",
            "Special",
            "Pok%C3%A9mon_(disambiguation)"
        ]

        for item in blacklist:

            if item in href:
                return False

        return "_(Pok%C3%A9mon)" in href

    # =====================================================
    # SAVE JSON
    # =====================================================

    def save_json(self):

        data = []

        for url in sorted(self.pokemon_links):

            pokemon_name = (
                url.split("/wiki/")[-1]
                .replace("_(Pok%C3%A9mon)", "")
                .replace("_", " ")
            )

            data.append({
                "name": pokemon_name,
                "url": url
            })

        with open(
            OUTPUT_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                data,
                f,
                ensure_ascii=False,
                indent=4
            )

        print(
            f"\n[OK] {len(data)} Pokémons "
            f"salvos em {OUTPUT_FILE}"
        )


# =====================================================
# MAIN
# =====================================================

if __name__ == "__main__":
    crawler = PokemonCrawler()
    crawler.run(max_pages=100)