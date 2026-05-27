from bs4 import BeautifulSoup
from dataclasses import dataclass, asdict
from typing import List
import re


@dataclass
class Ability:
    name: str
    hidden: bool


@dataclass
class Pokemon:
    national_number: int
    name: str
    category: str
    image_url: str
    types: List[str]
    abilities: List[Ability]


class BulbapediaPokemonParser:

    def __init__(self, html: str):

        self.soup = BeautifulSoup(html, "html.parser")

        self.infobox = self.soup.select_one("table.infobox")

        if not self.infobox:
            raise Exception("Infobox não encontrada")

    def parse(self) -> Pokemon:

        return Pokemon(
            national_number=self.parse_national_number(),
            name=self.parse_name(),
            category=self.parse_category(),
            image_url=self.parse_image(),
            types=self.parse_types(),
            abilities=self.parse_abilities()
        )

    # =========================================================
    # GENERAL DATA
    # =========================================================

    def parse_name(self) -> str:

        big = self.infobox.select_one("big big b")

        return self.clean(big.get_text())

    def parse_category(self) -> str:

        link = self.infobox.select_one(
            'a[href*="Pok%C3%A9mon_category"]'
        )

        return self.clean(link.get_text())

    def parse_national_number(self) -> int:

        text = self.infobox.get_text(" ", strip=True)

        match = re.search(r"#(\d+)", text)

        if not match:
            return 0

        return int(match.group(1))

    # =========================================================
    # IMAGE
    # =========================================================

    def parse_image(self) -> str:

        img = self.infobox.select_one(
            'img[alt]'
        )

        if not img:
            return ""

        return img.get("src", "")

    # =========================================================
    # TYPES
    # =========================================================

    def parse_types(self) -> List[str]:

        types = []

        type_section = self.find_section("Type")

        if not type_section:
            return types

        links = type_section.select(
            'a[href*="(type)"]'
        )

        for link in links:

            type_name = self.clean(link.get_text())

            if (
                type_name
                and type_name != "Unknown"
                and type_name not in types
            ):
                types.append(type_name)

        return types

    # =========================================================
    # ABILITIES
    # =========================================================

    def parse_abilities(self) -> List[Ability]:

        abilities = []

        section = self.find_section("Abilities")

        if not section:
            return abilities

        cells = section.select("td")

        for cell in cells:

            style = cell.get("style", "")

            # ignora hidden td
            if "display: none" in style:
                continue

            link = cell.select_one(
                'a[href*="Ability"]'
            )

            if not link:
                continue

            name = self.clean(link.get_text())

            hidden = (
                "Hidden Ability"
                in cell.get_text()
            )

            abilities.append(
                Ability(
                    name=name,
                    hidden=hidden
                )
            )

        return abilities

    # =========================================================
    # HELPERS
    # =========================================================

    def find_section(self, title: str):

        rows = self.infobox.select("tr")

        for row in rows:

            text = row.get_text(" ", strip=True)

            if title in text:
                return row

        return None

    def clean(self, value: str) -> str:

        value = value.strip()

        value = re.sub(r"\s+", " ", value)

        return value