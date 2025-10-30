"""High‑level business operations for the seguradora application.

The functions defined in this module provide an API for creating,
updating and retrieving entities in the relational database while
ensuring that corresponding audit records are written to MongoDB.
Each operation manages its own session and handles exceptions by
rolling back the transaction when necessary.  To customise the
underlying database engines (e.g. for testing), monkey‑patch
``seguradora.db.mysql.SessionLocal`` and ``seguradora.db.mongo.log_event``.

Examples
--------

>>> from seguradora.services import criar_cliente, emitir_apolice
>>> cliente = criar_cliente("João", "11144477735", date(1980, 5, 1), "11999999999", "joao@mail.com")
>>> seguro = criar_seguro("S1", "Automóvel", 50000, 1200)
>>> apolice = emitir_apolice("11144477735", "S1", date(2025, 1, 1), date(2026, 1, 1))

"""

from __future__ import annotations

import datetime as _dt
from typing import Optional

from .db.mysql import SessionLocal
from .db.mongo import log_event, salvar_documento_sinistro
from .models import Apolice, Cliente, Seguro, Sinistro, Usuario


def _parse_date(value: str | _dt.date) -> _dt.date:
    """Parse a date from a string or return it unchanged.

    Parameters
    ----------
    value : str or datetime.date
        A date string in ``YYYY-MM-DD`` format or an existing date
        object.

    Returns
    -------
    datetime.date
        A date object.  If the input is a string, it will be parsed
        using :func:`datetime.date.fromisoformat`.
    """
    if isinstance(value, _dt.date):
        return value
    return _dt.date.fromisoformat(value)


def criar_cliente(
    nome: str,
    cpf: str,
    data_nasc: str | _dt.date,
    telefone: Optional[str] = None,
    email: Optional[str] = None,
) -> Cliente:
    """Create a new client and persist it to the database.

    Parameters
    ----------
    nome : str
        Full name of the client.
    cpf : str
        CPF of the client (must be unique).
    data_nasc : str or datetime.date
        Date of birth in ``YYYY-MM-DD`` format or a date object.
    telefone : str, optional
        Contact phone number.
    email : str, optional
        Contact e‑mail address.

    Returns
    -------
    Cliente
        The newly created client instance with an assigned ID.

    Raises
    ------
    ValueError
        If a client with the same CPF already exists.
    """
    session = SessionLocal()
    try:
        # Check for existing client with same CPF
        if session.query(Cliente).filter_by(cpf=cpf).first():
            raise ValueError(f"Cliente com CPF {cpf} já existe")
        data = _parse_date(data_nasc)
        cliente = Cliente(
            nome=nome,
            cpf=cpf,
            data_nasc=data,
            telefone=telefone,
            email=email,
        )
        session.add(cliente)
        session.commit()
        # Log creation com timestamp
        log_event(
            "criar_cliente",
            {
                "ts": _dt.datetime.utcnow().isoformat(),
                "cliente_id": cliente.id,
                "cpf": cpf,
                "nome": nome,
            },
        )
        return cliente
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def criar_seguro(
    codigo: str,
    tipo: str,
    valor_segurado: float,
    premio: float,
) -> Seguro:
    """Create a new insurance product and persist it to the database."""
    session = SessionLocal()
    try:
        if session.query(Seguro).filter_by(codigo=codigo).first():
            raise ValueError(f"Seguro com código {codigo} já existe")
        seguro = Seguro(
            codigo=codigo,
            tipo=tipo,
            valor_segurado=valor_segurado,
            premio=premio,
        )
        session.add(seguro)
        session.commit()
        log_event(
            "criar_seguro",
            {
                "ts": _dt.datetime.utcnow().isoformat(),
                "seguro_id": seguro.id,
                "codigo": codigo,
                "tipo": tipo,
            },
        )
        return seguro
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def emitir_apolice(
    cliente_cpf: str,
    seguro_codigo: str,
    inicio: str | _dt.date,
    fim: str | _dt.date,
) -> Apolice:
    """Issue a new policy for a client and insurance product.

    A sequential policy number will be generated automatically.  The
    operation is logged to MongoDB.
    """
    session = SessionLocal()
    try:
        cliente = session.query(Cliente).filter_by(cpf=cliente_cpf).first()
        if not cliente:
            raise ValueError(f"Cliente com CPF {cliente_cpf} não encontrado")
        seguro = session.query(Seguro).filter_by(codigo=seguro_codigo).first()
        if not seguro:
            raise ValueError(f"Seguro com código {seguro_codigo} não encontrado")
        # Determine next policy number
        max_pol = session.query(Apolice).order_by(Apolice.numero.desc()).first()
        next_num = (max_pol.numero + 1) if max_pol else 1
        apolice = Apolice(
            numero=next_num,
            cliente=cliente,
            seguro=seguro,
            inicio=_parse_date(inicio),
            fim=_parse_date(fim),
            ativa=True,
        )
        session.add(apolice)
        session.commit()
        log_event(
            "emitir_apolice",
            {
                "ts": _dt.datetime.utcnow().isoformat(),
                "apolice_numero": apolice.numero,
                "cliente_cpf": cliente_cpf,
                "seguro_codigo": seguro_codigo,
            },
        )
        return apolice
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def cancelar_apolice(numero: int) -> None:
    """Cancel an existing policy by its policy number."""
    session = SessionLocal()
    try:
        apolice = session.query(Apolice).filter_by(numero=numero).first()
        if not apolice:
            raise ValueError(f"Apolice com número {numero} não encontrada")
        apolice.ativa = False
        session.commit()
        log_event(
            "cancelar_apolice",
            {
                "ts": _dt.datetime.utcnow().isoformat(),
                "apolice_numero": numero,
            },
        )
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def abrir_sinistro(
    numero_apolice: int,
    descricao: str,
    data: str | _dt.date,
) -> Sinistro:
    """Open a new claim against a policy."""
    session = SessionLocal()
    try:
        apolice = session.query(Apolice).filter_by(numero=numero_apolice).first()
        if not apolice:
            raise ValueError(f"Apolice com número {numero_apolice} não encontrada")
        sinistro = Sinistro(
            apolice=apolice,
            descricao=descricao,
            data=_parse_date(data),
            status="aberto",
        )
        session.add(sinistro)
        session.commit()
        # Registrar log e salvar documento básico no MongoDB
        log_event(
            "abrir_sinistro",
            {
                "ts": _dt.datetime.utcnow().isoformat(),
                "apolice_numero": numero_apolice,
                "sinistro_id": sinistro.id,
            },
        )
        # Salvar um documento associado ao sinistro (exemplo: descrição do sinistro)
        try:
            salvar_documento_sinistro(sinistro.id, {"descricao": descricao})
        except Exception:
            # Não interromper a execução se a persistência do documento falhar
            pass
        return sinistro
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def fechar_sinistro(sinistro_id: int) -> None:
    """Close an existing claim by its ID."""
    session = SessionLocal()
    try:
        sinistro = session.query(Sinistro).get(sinistro_id)
        if not sinistro:
            raise ValueError(f"Sinistro com ID {sinistro_id} não encontrado")
        sinistro.status = "fechado"
        session.commit()
        log_event(
            "fechar_sinistro",
            {
                "ts": _dt.datetime.utcnow().isoformat(),
                "sinistro_id": sinistro_id,
            },
        )
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def criar_usuario(
    nome: str,
    login: str,
    senha: str,
    papel: str,
) -> Usuario:
    """Cadastrar um novo usuário no sistema.

    Esta função cria e persiste um usuário com os dados fornecidos.  O
    login deve ser único.  Após o ``commit``, um log de auditoria é
    registrado no MongoDB com timestamp.

    Parameters
    ----------
    nome : str
        Nome completo do usuário.
    login : str
        Nome de usuário para autenticação (deve ser único).
    senha : str
        Senha em texto plano (nesta prova de conceito; em produção
        deveria ser armazenada com hash/salt).
    papel : str
        Papel ou perfil do usuário (ex.: ``admin``, ``corretor``).

    Returns
    -------
    Usuario
        Instância criada com ``id`` atribuído.

    Raises
    ------
    ValueError
        Se já existir um usuário com o mesmo ``login``.
    """
    session = SessionLocal()
    try:
        if session.query(Usuario).filter_by(login=login).first():
            raise ValueError(f"Usuário com login {login} já existe")
        usuario = Usuario(nome=nome, login=login, senha=senha, papel=papel)
        session.add(usuario)
        session.commit()
        log_event(
            "criar_usuario",
            {
                "ts": _dt.datetime.utcnow().isoformat(),
                "usuario_id": usuario.id,
                "login": login,
                "papel": papel,
            },
        )
        return usuario
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()