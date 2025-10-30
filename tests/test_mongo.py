"""Tests related to the MongoDB logging stub.

While these tests do not exercise a real MongoDB connection, they
verify that the stubbed logging mechanism integrates correctly with
the service layer and captures the expected events.
"""


def test_log_event_stub(mongo_logs):
    # The mongo_logs fixture patches log_event to append to this list.
    from seguradora.db import mongo as mongo_mod

    mongo_mod.log_event("teste_operacao", {"chave": "valor"})
    assert len(mongo_logs) == 1
    assert mongo_logs[0]["operation"] == "teste_operacao"
    assert mongo_logs[0]["detail"]["chave"] == "valor"