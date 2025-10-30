"""SQLAlchemy engine and session configuration for MySQL.

This module encapsulates creation of SQLAlchemy engines and session
factories bound to a MySQL server.  It reads connection parameters
from environment variables (see :mod:`seguradora.db` for a full
description) and exposes a :class:`sqlalchemy.orm.sessionmaker`
instance under the name :data:`SessionLocal`.  Using a factory rather
than a global session ensures that each operation obtains its own
transactional context and connections are recycled appropriately.

Example
-------

>>> from seguradora.db.mysql import SessionLocal, create_tables
>>> from seguradora.models import Cliente
>>> create_tables()
>>> with SessionLocal() as session:
...     novo_cliente = Cliente(nome="Alice", cpf="123", data_nasc=date(1990, 1, 1))
...     session.add(novo_cliente)
...     session.commit()

"""

from __future__ import annotations

import os
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def _build_mysql_url() -> str:
    """Construct a SQLAlchemy connection URL for MySQL.

    The following precedence is applied:

    1. If the environment variable ``MYSQL_URL`` is defined, its
       contents are returned verbatim.
    2. Otherwise a URL is constructed from individual parameters
       ``MYSQL_USER``, ``MYSQL_PASSWORD``, ``MYSQL_HOST``, ``MYSQL_PORT``
       and ``MYSQL_DB`` using the PyMySQL dialect.

    Returns
    -------
    str
        A SQLAlchemy URL suitable for passing to
        :func:`sqlalchemy.create_engine`.
    """
    url = os.environ.get("MYSQL_URL")
    if url:
        return url
    user = os.environ.get("MYSQL_USER", "root")
    password = os.environ.get("MYSQL_PASSWORD", "")
    host = os.environ.get("MYSQL_HOST", "localhost")
    port = os.environ.get("MYSQL_PORT", "3306")
    db = os.environ.get("MYSQL_DB", "seguradora")
    return f"mysql+pymysql://{user}:{password}@{host}:{port}/{db}"


def get_engine(echo: bool = False):
    """Return a SQLAlchemy engine bound to the configured MySQL database.

    Parameters
    ----------
    echo : bool, optional
        If ``True``, SQLAlchemy will log all generated SQL statements to
        standard output.  Defaults to ``False``.

    Returns
    -------
    sqlalchemy.engine.Engine
        An engine instance connected to the configured MySQL server.
    """
    url = _build_mysql_url()
    # Note: The `mysql` driver requires the PyMySQL package.  The
    # application code imports this module but does not execute any
    # database operations at module import time, so the import error
    # will be raised only when an engine is actually created.  To run
    # tests without MySQL, patch this function to return an SQLite
    # engine instead.
    engine = create_engine(url, echo=echo)
    return engine


def get_sessionmaker(engine=None):
    """Create a new sessionmaker bound to the given engine.

    This helper exists primarily to facilitate testing.  In normal
    operation the module‑level :data:`SessionLocal` should be used.

    Parameters
    ----------
    engine : sqlalchemy.engine.Engine, optional
        The engine to bind sessions to.  If omitted, a new engine is
        created via :func:`get_engine`.

    Returns
    -------
    sqlalchemy.orm.sessionmaker
        A configured sessionmaker factory.
    """
    if engine is None:
        engine = get_engine()
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Create the default session factory bound to the configured engine.
SessionLocal = get_sessionmaker()


def create_tables() -> None:
    """Create all tables defined by the ORM models in the configured database.

    Importing this function will not create any tables immediately; it
    simply references the :mod:`seguradora.models` module to populate
    its metadata registry.  When invoked, it calls
    :meth:`sqlalchemy.schema.MetaData.create_all` on the engine bound to
    :data:`SessionLocal`.  If the tables already exist, this call has
    no effect.
    """
    # The models module must be imported here to register the mapped
    # classes with SQLAlchemy's metadata.  Otherwise no tables will be
    # created.
    from .. import models  # noqa: F401

    engine = SessionLocal.kw['bind']  # type: ignore[attr-defined]
    # Fallback if the above lookup fails (e.g. if SessionLocal was
    # replaced at runtime).  In that case, derive the engine from a
    # new session.
    if engine is None:
        session = SessionLocal()
        engine = session.get_bind()
        session.close()
    models.Base.metadata.create_all(bind=engine)