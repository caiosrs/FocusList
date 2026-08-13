"""
Configuracao do aplicativo.

Tudo fica em um unico arquivo JSON dentro de %APPDATA%\\FocusList\\config.json
(no Linux/Mac cai em ~/.focuslist/config.json).

Estrutura:
{
  "opacity": 0.5,               # 0.15 a 1.0
  "accent": "#5EEAD4",          # cor de destaque (checkbox marcado / titulo)
  "background": "#111827",      # cor do fundo do painel
  "text": "#F9FAFB",            # cor do texto
  "font_size": 13,
  "show_overlay": true,
  "compact": true,              # modo minimizado: so icone + quadradinho
  "items": [
      {"icon": "\\ud83d\\udcbb", "title": "Codar", "description": "...", "done": false}
  ]
}
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

APP_NAME = "FocusList"

DEFAULT_ITEMS = [
    {"icon": "☀️", "title": "Bom dia", "description": "Beber agua e alongar", "done": False},
    {"icon": "📋", "title": "Planejar", "description": "Listar as 3 tarefas mais importantes", "done": False},
    {"icon": "💻", "title": "Foco", "description": "Bloco de trabalho profundo de 90 min", "done": False},
    {"icon": "📧", "title": "E-mails", "description": "Responder mensagens pendentes", "done": False},
    {"icon": "🏁", "title": "Fechar o dia", "description": "Revisar o que ficou pendente", "done": False},
]

DEFAULTS: dict[str, Any] = {
    "opacity": 0.5,
    "accent": "#5EEAD4",
    "background": "#111827",
    "text": "#F9FAFB",
    "font_size": 13,
    "show_overlay": True,
    "compact": True,
    "items": DEFAULT_ITEMS,
}


def config_dir() -> Path:
    base = os.environ.get("APPDATA")
    if base:
        return Path(base) / APP_NAME
    return Path.home() / f".{APP_NAME.lower()}"


def config_path() -> Path:
    return config_dir() / "config.json"


@dataclass
class Config:
    """Wrapper simples em cima de um dicionario, com load/save."""

    data: dict[str, Any] = field(default_factory=lambda: json.loads(json.dumps(DEFAULTS)))

    @classmethod
    def load(cls) -> "Config":
        path = config_path()
        data = json.loads(json.dumps(DEFAULTS))
        if path.exists():
            try:
                saved = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(saved, dict):
                    data.update(saved)
            except (json.JSONDecodeError, OSError):
                pass  # config corrompido -> volta para o padrao
        return cls(data)

    def save(self) -> None:
        path = config_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    # atalhos de leitura -------------------------------------------------
    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, DEFAULTS.get(key, default))

    def set(self, key: str, value: Any) -> None:
        self.data[key] = value

    @property
    def items(self) -> list[dict[str, Any]]:
        return self.data.setdefault("items", [])
