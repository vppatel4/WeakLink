import sys
from pathlib import Path

import pytest
from sqlalchemy.exc import OperationalError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))

from db import get_engine  # noqa: E402


@pytest.fixture(scope="session")
def engine():
    try:
        return get_engine()
    except KeyError as error:
        pytest.skip(f"database settings are missing: {error}")


@pytest.fixture
def conn(engine):
    """A database connection whose changes are always undone after the test."""
    try:
        connection = engine.connect()
    except OperationalError as error:
        pytest.skip(f"database is not available: {error}")
    yield connection
    connection.rollback()
    connection.close()
