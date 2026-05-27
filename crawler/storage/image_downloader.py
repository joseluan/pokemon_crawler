"""
Responsável por fazer download e salvar imagens dos Pokémon.
"""

from __future__ import annotations

import logging
import os
import re
from pathlib import Path
from typing import Optional

log = logging.getLogger(__name__)

IMAGES_DIR = Path("/opt/airflow/images")


class ImageDownloader:
    """Faz download de imagens e as salva em disco, retornando o caminho local."""

    def __init__(self, http_client):
        self.client = http_client
        IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    async def download(self, image_url: Optional[str], pokemon_name: str) -> Optional[str]:
        """
        Baixa a imagem e salva em /opt/airflow/images/<nome>.png.
        
        Returns:
            Caminho relativo do arquivo salvo, ou None em caso de falha
        """
        if not image_url:
            log.warning("[%s] No image URL provided", pokemon_name)
            return None

        # Normaliza o nome para nome de arquivo seguro
        safe_name = re.sub(r"[^\w\-]", "_", pokemon_name).lower()
        
        # Determina extensão pelo URL
        ext = ".png"
        if ".jpg" in image_url.lower():
            ext = ".jpg"
        elif ".gif" in image_url.lower():
            ext = ".gif"
        
        filename = f"{safe_name}{ext}"
        filepath = IMAGES_DIR / filename

        # Não baixa novamente se já existe
        if filepath.exists():
            log.debug("[%s] Image already cached: %s", pokemon_name, filepath)
            return str(filepath)

        try:
            image_bytes = await self.client.get_binary(image_url)
            filepath.write_bytes(image_bytes)
            log.info("[%s] Image saved: %s (%d bytes)", pokemon_name, filepath, len(image_bytes))
            return str(filepath)
        except Exception as exc:
            log.error("[%s] Failed to download image from %s: %s", pokemon_name, image_url, exc)
            return None
