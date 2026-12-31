import sys
from pathlib import Path

import pytest
from sqlalchemy.exc import OperationalError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))

from db import get_engine  # noqa: E402


@pytest.fixture(scope="session")
def engine():
    """Connect once. If that fails, every test that needs the database is skipped."""
    try:
        db = get_engine()
        db.connect().close()
    except KeyError as error:
        pytest.skip(f"database settings are missing: {error}")
    except OperationalError:
        pytest.skip("database is not available")
    return db


@pytest.fixture
def conn(engine):
    """A database connection whose changes are always undone after the test."""
    connection = engine.connect()
    yield connection
    connection.rollback()
    connection.close()
