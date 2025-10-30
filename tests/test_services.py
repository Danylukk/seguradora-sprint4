"""Tests for high‑level service functions.

These tests exercise the public API exported by
:mod:`seguradora.services`.  The in‑memory database and fake log
function fixtures provided by :mod:`tests.conftest` ensure that
operations are performed without side effects on external systems.
"""

from datetime import date

import pytest

from seguradora import services
from seguradora.models import Cliente, Seguro, Apolice, Sinistro


def test_criar_cliente(session, mongo_logs):
    cliente = services.criar_cliente(
        nome="José",
        cpf="22233344455",
        data_nasc=date(1992, 7, 21),
        telefone="11977775555",
        email="jose@example.com",
    )
    # Verify persisted
    assert cliente.id is not None
    stored = session.query(Cliente).filter_by(cpf="22233344455").one()
    assert stored.nome == "José"
    # Verify log entry
    assert any(log["operation"] == "criar_cliente" for log in mongo_logs)


def test_emitir_e_cancelar_apolice(session, mongo_logs):
    # Pre‑create client and insurance
    c = services.criar_cliente("Ana", "55566677788", date(1995, 1, 1))
    s = services.criar_seguro("S10", "Automóvel", 30000, 1000)
    ap = services.emitir_apolice("55566677788", "S10", date(2025, 1, 1), date(2025, 12, 31))
    # Assertions
    assert ap.numero is not None
    stored = session.query(Apolice).filter_by(numero=ap.numero).one()
    assert stored.cliente.cpf == "55566677788"
    # Cancel
    services.cancelar_apolice(ap.numero)
    assert not stored.ativa
    # Verify logs contain both operations
    ops = [log["operation"] for log in mongo_logs]
    assert "emitir_apolice" in ops
    assert "cancelar_apolice" in ops


def test_abrir_e_fechar_sinistro(session, mongo_logs):
    # Setup: client, insurance, policy
    services.criar_cliente("Beatriz", "99988877766", date(1987, 3, 4))
    services.criar_seguro("S20", "Vida", 150000, 2000)
    ap = services.emitir_apolice("99988877766", "S20", date(2025, 4, 1), date(2026, 4, 1))
    sinistro = services.abrir_sinistro(ap.numero, "Acidente doméstico", date(2025, 5, 20))
    assert sinistro.status == "aberto"
    # Close claim
    services.fechar_sinistro(sinistro.id)
    # Fetch updated
    updated = session.query(Sinistro).filter_by(id=sinistro.id).one()
    assert updated.status == "fechado"
    # Logs
    ops = [log["operation"] for log in mongo_logs]
    assert "abrir_sinistro" in ops
    assert "fechar_sinistro" in ops