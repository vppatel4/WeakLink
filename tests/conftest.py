import sys
from pathlib import Path

import pytest
from sqlalchemy.exc import OperationalError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))

from db import get_engine  # noqa: E402


@pytest.fixture
def conn():
    """A database connection whose changes are always undone after the test."""
    try:
        connection = get_engine().connect()
    except (KeyError, OperationalError) as error:
        pytest.skip(f"database is not available: {error}")
    yield connection
    connection.rollback()
    connection.close()
