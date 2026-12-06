"""Configuración central. Todo es sobreescribible por variables de entorno."""
from __future__ import annotations

import os
import secrets
import sys
from pathlib import Path


def resource_path(relative: str) -> Path:
    """Ruta a un recurso, tanto en desarrollo como dentro del .exe de PyInstaller."""
    base = getattr(sys, "_MEIPASS", None)
    root = Path(base) if base else Path(__file__).resolve().parent.parent
    return root / relative


def data_dir() -> Path:
    """Carpeta persistente del usuario (la base de datos NO vive dentro del .exe)."""
    root = os.environ.get("APPDATA") or str(Path.home() / ".local" / "share")
    path = Path(root) / "RetailPulse"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _load_secret() -> str:
    """JWT secret: variable de entorno o uno aleatorio generado una sola vez."""
    env = os.environ.get("RETAILPULSE_SECRET")
    if env:
        return env
    key_file = data_dir() / "secret.key"
    if not key_file.exists():
        key_file.write_text(secrets.token_hex(32))
    return key_file.read_text().strip()


DATABASE_URL = os.environ.get(
    "RETAILPULSE_DB", f"sqlite:///{(data_dir() / 'retailpulse.db').as_posix()}"
)
SECRET_KEY = _load_secret()
TOKEN_MINUTES = int(os.environ.get("RETAILPULSE_TOKEN_MINUTES", "480"))
SEED_DEMO = os.environ.get("RETAILPULSE_SEED", "1") == "1"
STATIC_DIR = resource_path("app/static")
