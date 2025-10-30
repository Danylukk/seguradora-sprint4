"""Pytest fixtures for the seguradora test suite.

These fixtures provide an in‑memory SQLite database for testing the
relational layer and stub out the MongoDB logging functions.  By
patching the underlying session factory and log function, the service
layer can be exercised without requiring a running MySQL or MongoDB
server.  See individual fixtures for details.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import seguradora
from seguradora import models


@pytest.fixture(scope="session")
def engine():
    """Create an in‑memory SQLite engine for tests.

    Using an in‑memory database accelerates tests and avoids any side
    effects on real databases.  All tables defined in
    :mod:`seguradora.models` are created on this engine.
    """
    eng = create_engine("sqlite:///:memory:")
    models.Base.metadata.create_all(bind=eng)
    return eng


@pytest.fixture(scope="session")
def session_factory(engine):
    """Return a sessionmaker bound to the test engine."""
    return sessionmaker(bind=engine)


@pytest.fixture
def session(session_factory):
    """Provide a new database session for a single test.

    The session is rolled back and closed after the test completes.
    """
    session = session_factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture(autouse=True)
def patch_db(monkeypatch, session_factory):
    """Patch the default SessionLocal to use the in‑memory sessionmaker.

    Service functions import SessionLocal from ``seguradora.db.mysql``.
    To test those functions without touching a real MySQL server we
    replace the SessionLocal attribute on that module with our own
    factory bound to the in‑memory SQLite engine.  This fixture is
    marked ``autouse`` so it applies to all tests automatically.
    """
    import seguradora.db.mysql as mysql_mod
    original = mysql_mod.SessionLocal
    mysql_mod.SessionLocal = session_factory
    try:
        yield
    finally:
        mysql_mod.SessionLocal = original


@pytest.fixture
def mongo_logs(monkeypatch):
    """Stub out the MongoDB logging function to capture logs.

    Instead of writing to a real MongoDB instance, captured logs are
    appended to a list.  Tests can inspect this list to assert that
    correct audit events were emitted.
    """
    from seguradora.db import mongo as mongo_mod
    logs: list[dict] = []

    def fake_log_event(operation, detail):
        logs.append({"operation": operation, "detail": detail})

    # Replace the log_event function with our fake
    monkeypatch.setattr(mongo_mod, "log_event", fake_log_event)
    return logs