"""Tests for error scenarios and user creation.

These tests extend the coverage of the service layer by checking
conditions de erro (operações inválidas) e criação de usuários.
"""

from datetime import date

import pytest

from seguradora import services


def test_cancelar_apolice_inexistente(session, mongo_logs):
    """Cancelar uma apólice inexistente deve lançar ValueError."""
    with pytest.raises(ValueError):
        services.cancelar_apolice(999)


def test_emitir_apolice_cliente_inexistente(session, mongo_logs):
    """Emitir uma apólice para um cliente inexistente deve falhar."""
    # Criar um seguro válido
    services.criar_seguro("S30", "Vida", 10000, 500)
    with pytest.raises(ValueError):
        services.emitir_apolice(
            "00000000000", "S30", date(2025, 1, 1), date(2025, 12, 31)
        )


def test_criar_usuario_duplicado(session, mongo_logs):
    """Testa a criação de usuários e verificação de duplicidade de login."""
    usuario = services.criar_usuario("Administrador", "admin", "senha123", "admin")
    assert usuario.id is not None
    # Deve ter registrado o log
    assert any(log["operation"] == "criar_usuario" for log in mongo_logs)
    # Tentar criar outro usuário com o mesmo login deve lançar erro
    with pytest.raises(ValueError):
        services.criar_usuario("Outro", "admin", "outra", "user")