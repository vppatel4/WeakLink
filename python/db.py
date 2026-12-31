"""Shared database connection. Settings come from the .env file."""
import os
from pathlib import Path

from sqlalchemy import URL, create_engine

ROOT = Path(__file__).resolve().parent.parent


def read_settings():
    settings = {}
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                name, value = line.split("=", 1)
                settings[name.strip()] = value.strip()
    # Real environment variables win, which is useful in CI.
    settings.update({k: v for k, v in os.environ.items() if k.startswith("POSTGRES_")})
    return settings


def get_engine():
    s = read_settings()
    return create_engine(
        URL.create(
            "postgresql+psycopg",
            username=s["POSTGRES_USER"],
            password=s["POSTGRES_PASSWORD"],
            host=s.get("POSTGRES_HOST", "127.0.0.1"),
            port=int(s["POSTGRES_PORT"]),
            database=s["POSTGRES_DB"],
        )
    )
