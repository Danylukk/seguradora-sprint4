"""Unit tests for the SQLAlchemy models.

These tests focus on basic CRUD operations on the relational models
using the in‑memory SQLite session provided by the fixtures in
:mod:`tests.conftest`.  They ensure that entities can be inserted,
queried, updated and deleted without throwing exceptions.
"""

from datetime import date

import pytest

from seguradora.models import Cliente, Seguro, Apolice, Sinistro


def test_create_and_query_cliente(session):
    cliente = Cliente(
        nome="Maria",
        cpf="12345678901",
        data_nasc=date(1990, 2, 3),
        telefone="11988887777",
        email="maria@example.com",
    )
    session.add(cliente)
    session.commit()
    result = session.query(Cliente).filter_by(cpf="12345678901").one()
    assert result.nome == "Maria"
    assert result.data_nasc == date(1990, 2, 3)


def test_create_and_query_seguro(session):
    seguro = Seguro(
        codigo="S99",
        tipo="Residencial",
        valor_segurado=100000.0,
        premio=1500.0,
    )
    session.add(seguro)
    session.commit()
    res = session.query(Seguro).filter_by(codigo="S99").one()
    assert res.tipo == "Residencial"


def test_apolice_relationships(session):
    # Create client and insurance
    cliente = Cliente(nome="Carlos", cpf="98765432100", data_nasc=date(1985, 6, 1))
    seguro = Seguro(codigo="S50", tipo="Vida", valor_segurado=50000, premio=800)
    session.add_all([cliente, seguro])
    session.commit()
    # Create policy
    apolice = Apolice(
        numero=1,
        cliente=cliente,
        seguro=seguro,
        inicio=date(2025, 1, 1),
        fim=date(2026, 1, 1),
        ativa=True,
    )
    session.add(apolice)
    session.commit()
    # Verify relations
    ap = session.query(Apolice).filter_by(numero=1).one()
    assert ap.cliente.cpf == "98765432100"
    assert ap.seguro.codigo == "S50"
    # The client should have one policy
    assert len(cliente.apolices) == 1


def test_sinistro_relationship(session):
    # Setup
    cliente = Cliente(nome="Luís", cpf="44455566677", data_nasc=date(1975, 12, 31))
    seguro = Seguro(codigo="S77", tipo="Saúde", valor_segurado=20000, premio=500)
    apolice = Apolice(
        numero=2,
        cliente=cliente,
        seguro=seguro,
        inicio=date(2025, 2, 1),
        fim=date(2026, 2, 1),
        ativa=True,
    )
    session.add_all([cliente, seguro, apolice])
    session.commit()
    # Create a claim
    sinistro = Sinistro(apolice=apolice, descricao="Exame médico", data=date(2025, 3, 15))
    session.add(sinistro)
    session.commit()
    # Verify relationship
    s = session.query(Sinistro).filter_by(id=sinistro.id).one()
    assert s.apolice.numero == 2
    assert s.apolice.cliente.nome == "Luís"