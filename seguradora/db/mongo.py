"""PyMongo helpers for connecting to MongoDB and logging audit events.

This module centralises the creation of a MongoDB client and exposes
simple functions to access collections and write log entries.  By
sharing a single client instance at the module level we avoid
reconnecting on every operation.  During testing these functions can
be monkey‑patched to use an in‑memory implementation such as
``mongomock`` or to capture logs without touching a real database.

Environment variables controlling the connection are documented in
:mod:`seguradora.db`.
"""

from __future__ import annotations

import os
from typing import Any, Dict

try:
    from pymongo import MongoClient
except ImportError:
    # ``pymongo`` is an optional dependency.  The application code will
    # only attempt to import it when the functions in this module are
    # called.  If it is not installed, an ImportError will be raised.
    MongoClient = None  # type: ignore[assignment]

_client = None  # type: ignore[var‑annotated]
_db = None  # type: ignore[var‑annotated]


def _ensure_client():
    """Ensure that a MongoClient has been created.

    If :data:`_client` is ``None`` and ``pymongo`` is available, a new
    :class:`pymongo.MongoClient` is constructed using the connection
    URI defined by the ``MONGO_URI`` environment variable.  If
    ``pymongo`` is not installed an ImportError is raised.  The
    created client is stored globally for reuse.
    """
    global _client
    if _client is not None:
        return
    if MongoClient is None:
        raise ImportError(
            "PyMongo is not installed.  Install pymongo or monkey‑patch "
            "seguradora.db.mongo.get_client() in your tests."
        )
    uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    _client = MongoClient(uri)


def get_client():
    """Return a MongoDB client configured via environment variables.

    Returns a shared :class:`pymongo.MongoClient` instance.  The first
    call triggers creation of the client using the URI from
    ``MONGO_URI``.  Subsequent calls return the cached client.
    """
    _ensure_client()
    return _client


def get_db():
    """Return the configured MongoDB database.

    The database name is read from the ``MONGO_DB`` environment
    variable or defaults to ``seguradora``.  A global cache ensures
    that the database handle is reused across calls.  This function
    requires that PyMongo is installed and a client has been created.
    """
    global _db
    if _db is None:
        db_name = os.environ.get("MONGO_DB", "seguradora")
        _db = get_client()[db_name]
    return _db


def get_collection(name: str):
    """Return a collection handle for the given collection name.

    Parameters
    ----------
    name : str
        The name of the collection to retrieve from the configured
        database.

    Returns
    -------
    pymongo.collection.Collection
        A collection object bound to the configured database.
    """
    return get_db()[name]


def log_event(operation: str, detail: Dict[str, Any]) -> None:
    """Insert an audit event into the ``logs`` collection.

    Each log entry contains the name of the operation and an arbitrary
    detail dictionary describing the context of that operation.  The
    entry is appended to the ``logs`` collection of the configured
    database.  If the operation fails an exception will propagate.

    Parameters
    ----------
    operation : str
        The name of the operation being logged (e.g. ``'emitir_apolice'``).
    detail : Dict[str, Any]
        Additional data to store alongside the operation name.  This
        should be serialisable to BSON (typically basic types).
    """
    col = get_collection("logs")
    col.insert_one({"operation": operation, "detail": detail})


def salvar_documento_sinistro(sinistro_id: int, conteudo: Dict[str, Any]) -> None:
    """Salvar um documento relacionado a um sinistro.

    Esta função cria (se ainda não existir) a coleção ``sinistros_docs`` e
    insere um documento contendo o identificador do sinistro e os dados
    complementares fornecidos.  Pode ser utilizada para anexar
    relatórios, imagens ou qualquer metadado desestruturado associado a
    um sinistro.  Caso a operação falhe, a exceção será propagada ao
    chamador.

    Parameters
    ----------
    sinistro_id : int
        Identificador do sinistro ao qual o documento pertence.
    conteudo : Dict[str, Any]
        Conteúdo do documento.  Deve ser serializável em BSON (tipos
        básicos, listas, dicionários aninhados etc.).
    """
    col = get_collection("sinistros_docs")
    col.insert_one({"sinistro_id": sinistro_id, "conteudo": conteudo})