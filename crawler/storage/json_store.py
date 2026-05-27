"""
Armazenamento em JSON com append seguro (não sobrescreve runs anteriores).
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)


class JsonStore:
    """Persiste lista de dicts como JSON formatado."""

    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)

    def save(self, records: list[dict]) -> None:
        """
        Salva os registros em JSON.
        Se o arquivo já existir, faz merge (append) dos novos registros
        evitando duplicatas pelo nome do Pokémon.
        """
        existing: list[dict] = []

        if self.filepath.exists():
            try:
                with self.filepath.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                    existing = data.get("pokemon", []) if isinstance(data, dict) else data
            except (json.JSONDecodeError, KeyError) as exc:
                log.warning("Could not read existing JSON, overwriting: %s", exc)

        # Merge: usa o nome como chave de deduplicação
        existing_names = {r.get("name") for r in existing}
        new_records = [r for r in records if r.get("name") not in existing_names]
        merged = existing + new_records

        output = {
            "metadata": {
                "last_updated": datetime.utcnow().isoformat(),
                "total_pokemon": len(merged),
            },
            "pokemon": merged,
        }

        with self.filepath.open("w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

        log.info(
            "Saved %d new records to %s (total: %d)",
            len(new_records), self.filepath, len(merged)
        )
