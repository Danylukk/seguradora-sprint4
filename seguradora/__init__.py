"""Top‑level package for the seguradora application.

This package implements a simple insurance management system with a hybrid
persistence layer. Core business entities such as clients, insurance
products, policies, claims and users live in a relational database (MySQL),
while additional logs and unstructured data are stored in MongoDB.  The
package exposes ORM models, connection helpers and service functions to
orchestrate operations across both databases.

Modules
=======

db.mysql
    Helpers for connecting to MySQL via SQLAlchemy.  Provides a session
    factory bound to a configurable engine and a convenience function to
    create all tables defined in :mod:`seguradora.models`.

db.mongo
    Helpers for connecting to MongoDB via PyMongo.  Exposes functions
    to obtain the current database/collection and to log audit events.

models
    SQLAlchemy declarative definitions for all core entities used by the
    application (Cliente, Seguro, Apolice, Sinistro, Usuario).

services
    High‑level business operations.  Functions defined here wrap
    transactional updates to the relational model and write
    corresponding audit records to the MongoDB log collection.

cli
    A minimal command line interface for interacting with the system.
    It prompts the user for input and invokes service functions to
    create clients, insurances, policies, claims, and to cancel
    policies or close claims.
"""

__all__ = [
    "models",
    "services",
    "db",
]