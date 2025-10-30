"""SQLAlchemy ORM models for the core business entities.

This module defines the relational schema for the insurance management
system using SQLAlchemy's declarative ORM.  Each class corresponds to
a table in the MySQL database and defines columns, primary keys,
foreign keys and relationships.  Relationships are configured with
``back_populates`` to allow bidirectional navigation between related
objects.

The tables defined here are:

``clientes``
    Stores client information (name, CPF, date of birth, contact
    details).  Each client may have multiple policies (``apolices``).

``seguros``
    Represents products offered by the insurer.  Each insurance has a
    unique code, a type (e.g. ``Automóvel``), an insured value and a
    premium.  One insurance product may back many policies.

``apolices``
    A policy issued to a client for a particular insurance product.
    Each policy has a sequential number, start and end dates and an
    ``ativa`` flag indicating whether it is active.  Policies are
    associated with exactly one client and one insurance product.  A
    policy may have multiple claims (``sinistros``).

``sinistros``
    Records of claims made against policies.  Each claim includes a
    description, the date of the incident and a status (``aberto`` or
    ``fechado``).  Claims belong to exactly one policy.

``usuarios``
    Users allowed to access the system.  This model is minimal and
    includes a name, login, password and role.  Authentication is not
    implemented in this prototype; the table exists to demonstrate
    storage of user credentials.
"""

from __future__ import annotations

import datetime as _dt
from typing import List

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship

# Base class from which all mapped classes will inherit.  It holds
# metadata used to create the table schema.  Declarative mapping
# avoids manual table definitions and provides a convenient object
# interface over the relational layer.
Base = declarative_base()


class Cliente(Base):
    """Model a client of the insurer.

    Parameters
    ----------
    nome : str
        Full name of the client.
    cpf : str
        CPF (Cadastro de Pessoas Físicas) identifier.  Must be
        unique across all clients.
    data_nasc : datetime.date
        Date of birth of the client.  May be ``None`` if unknown.
    telefone : str, optional
        Contact phone number for the client.
    email : str, optional
        Contact e‑mail address for the client.
    """

    __tablename__ = "clientes"

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    nome: str = Column(String(100), nullable=False)
    cpf: str = Column(String(11), unique=True, nullable=False)
    data_nasc: _dt.date | None = Column(Date, nullable=True)
    telefone: str | None = Column(String(20), nullable=True)
    email: str | None = Column(String(120), nullable=True)

    # One-to-many relationship to Apolice.  ``back_populates`` is
    # specified on both ends to define the bidirectional attribute
    # names.  The type hint List["Apolice"] helps static type checkers.
    apolices: List["Apolice"] = relationship(
        "Apolice", back_populates="cliente", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover - representation
        return f"<Cliente(id={self.id}, cpf={self.cpf}, nome={self.nome})>"


class Seguro(Base):
    """Model an insurance product offered by the insurer."""

    __tablename__ = "seguros"

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    codigo: str = Column(String(10), unique=True, nullable=False)
    tipo: str = Column(String(50), nullable=False)
    valor_segurado: float = Column(Float, nullable=False)
    premio: float = Column(Float, nullable=False)

    apolices: List["Apolice"] = relationship(
        "Apolice", back_populates="seguro", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Seguro(codigo={self.codigo}, tipo={self.tipo})>"


class Apolice(Base):
    """Model a policy issued to a client for a particular insurance."""

    __tablename__ = "apolices"

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    numero: int = Column(Integer, unique=True, nullable=False)
    cliente_id: int = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    seguro_id: int = Column(Integer, ForeignKey("seguros.id"), nullable=False)
    inicio: _dt.date = Column(Date, nullable=False)
    fim: _dt.date = Column(Date, nullable=False)
    ativa: bool = Column(Boolean, default=True, nullable=False)

    cliente: Cliente = relationship("Cliente", back_populates="apolices")
    seguro: Seguro = relationship("Seguro", back_populates="apolices")
    sinistros: List["Sinistro"] = relationship(
        "Sinistro", back_populates="apolice", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Apolice(numero={self.numero}, cliente_id={self.cliente_id})>"


class Sinistro(Base):
    """Model a claim against a policy."""

    __tablename__ = "sinistros"

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    apolice_id: int = Column(Integer, ForeignKey("apolices.id"), nullable=False)
    descricao: str = Column(Text, nullable=False)
    data: _dt.date = Column(Date, nullable=False)
    status: str = Column(String(20), default="aberto", nullable=False)

    apolice: Apolice = relationship("Apolice", back_populates="sinistros")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Sinistro(id={self.id}, apolice_id={self.apolice_id}, status={self.status})>"


class Usuario(Base):
    """Model a user allowed to access the system.

    This simple model stores login credentials and the role of a user.
    Authentication and authorisation are not implemented in this
    prototype; the table exists to demonstrate how a user could be
    persisted in the relational database.
    """

    __tablename__ = "usuarios"

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    nome: str = Column(String(100), nullable=False)
    login: str = Column(String(100), unique=True, nullable=False)
    senha: str = Column(String(100), nullable=False)
    papel: str = Column(String(50), nullable=False)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Usuario(id={self.id}, login={self.login}, papel={self.papel})>"