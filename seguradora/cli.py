"""Command‑line interface for the seguradora application.

This script provides a simple text menu for exercising the core
functionality of the insurance management system.  It prompts the
user for input, invokes service functions and displays the results.

The CLI is intentionally minimal and intended for demonstration
purposes.  In a production setting you might instead expose an API
using a web framework or implement a richer interface.

Run this module with ``python -m seguradora.cli`` to start the menu.
"""

from __future__ import annotations

import datetime as _dt
import sys

from . import db
from . import services


def _input_date(prompt: str) -> _dt.date:
    """Prompt the user for a date and parse it.

    The user must enter a date in ``YYYY-MM-DD`` format.  If parsing
    fails the user is prompted again.
    """
    while True:
        s = input(prompt)
        try:
            return _dt.date.fromisoformat(s)
        except ValueError:
            print("Data inválida. Use o formato AAAA-MM-DD.")


def menu() -> None:
    """Main loop for the text menu."""
    print("Inicializando banco de dados...")
    # Create tables if they do not exist yet.  This is idempotent.
    try:
        db.mysql.create_tables()
    except Exception as exc:
        print(f"Falha ao criar tabelas: {exc}")
    print("Bem‑vindo ao sistema de gestão de seguros!\n")
    while True:
        print(
            "\nSelecione uma opção:\n"
            "1 - Cadastrar cliente\n"
            "2 - Cadastrar seguro\n"
            "3 - Emitir apólice\n"
            "4 - Cancelar apólice\n"
            "5 - Abrir sinistro\n"
            "6 - Fechar sinistro\n"
            "7 - Cadastrar usuário\n"
            "8 - Sair"
        )
        escolha = input("Opção: ").strip()
        try:
            if escolha == "1":
                nome = input("Nome: ")
                cpf = input("CPF (11 dígitos, sem pontuação): ")
                data_nasc = _input_date("Data de nascimento (AAAA-MM-DD): ")
                telefone = input("Telefone (opcional): ") or None
                email = input("E‑mail (opcional): ") or None
                cliente = services.criar_cliente(
                    nome=nome,
                    cpf=cpf,
                    data_nasc=data_nasc,
                    telefone=telefone,
                    email=email,
                )
                print(f"Cliente criado com sucesso: {cliente}")
            elif escolha == "2":
                codigo = input("Código do seguro (ex.: S1): ")
                tipo = input("Tipo de seguro (ex.: Automóvel): ")
                valor = float(input("Valor segurado: "))
                premio = float(input("Prêmio: "))
                seguro = services.criar_seguro(
                    codigo=codigo,
                    tipo=tipo,
                    valor_segurado=valor,
                    premio=premio,
                )
                print(f"Seguro criado com sucesso: {seguro}")
            elif escolha == "3":
                cpf_cliente = input("CPF do cliente: ")
                cod_seguro = input("Código do seguro: ")
                inicio = _input_date("Data de início (AAAA-MM-DD): ")
                fim = _input_date("Data de fim (AAAA-MM-DD): ")
                apolice = services.emitir_apolice(
                    cliente_cpf=cpf_cliente,
                    seguro_codigo=cod_seguro,
                    inicio=inicio,
                    fim=fim,
                )
                print(f"Apólice emitida com sucesso: número {apolice.numero}")
            elif escolha == "4":
                numero = int(input("Número da apólice a cancelar: "))
                services.cancelar_apolice(numero)
                print("Apólice cancelada com sucesso.")
            elif escolha == "5":
                numero_apolice = int(input("Número da apólice: "))
                descricao = input("Descrição do sinistro: ")
                data_ocorr = _input_date("Data do sinistro (AAAA-MM-DD): ")
                sinistro = services.abrir_sinistro(
                    numero_apolice=numero_apolice,
                    descricao=descricao,
                    data=data_ocorr,
                )
                print(f"Sinistro aberto com ID {sinistro.id}.")
            elif escolha == "6":
                sinistro_id = int(input("ID do sinistro a fechar: "))
                services.fechar_sinistro(sinistro_id)
                print("Sinistro fechado com sucesso.")
            elif escolha == "7":
                # Cadastrar usuário
                nome_u = input("Nome do usuário: ")
                login_u = input("Login: ")
                senha_u = input("Senha: ")
                papel_u = input("Papel (ex.: admin, corretor, atendente): ")
                usuario = services.criar_usuario(
                    nome=nome_u,
                    login=login_u,
                    senha=senha_u,
                    papel=papel_u,
                )
                print(f"Usuário criado com sucesso: {usuario}")
            elif escolha == "8":
                print("Saindo...")
                break
            else:
                print("Opção inválida. Tente novamente.")
        except Exception as exc:
            print(f"Erro: {exc}")


if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\nEncerrado pelo usuário.")
        sys.exit(0)