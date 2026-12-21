import os
import sqlite3
from contextlib import closing

import pytest

from tests.helpers import valid_ticket


def audit_rows(ticket_id=None):
    query = "SELECT ticket_id, from_status, to_status FROM audit"
    params = ()
    if ticket_id is not None:
        query += " WHERE ticket_id = ?"
        params = (ticket_id,)
    with closing(sqlite3.connect(os.environ["TICKET_DB"])) as conn:
        return conn.execute(query + " ORDER BY id", params).fetchall()


def create_ticket(client):
    return client.post("/tickets", json=valid_ticket()).json()


def test_ca03_1_patch_valido_devuelve_200_y_persiste_el_estado(client):
    created = create_ticket(client)

    response = client.patch(
        f"/tickets/{created['id']}/status", json={"status": "in_progress"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"
    fetched = client.get(f"/tickets/{created['id']}").json()
    assert fetched["status"] == "in_progress"
    assert fetched == response.json()


def test_ca03_2_cada_patch_aceptado_genera_una_fila_de_auditoria(client):
    created = create_ticket(client)

    client.patch(f"/tickets/{created['id']}/status", json={"status": "in_progress"})
    client.patch(f"/tickets/{created['id']}/status", json={"status": "resolved"})

    assert audit_rows(created["id"]) == [
        (created["id"], "open", "in_progress"),
        (created["id"], "in_progress", "resolved"),
    ]


def test_transicion_a_mismo_estado_se_acepta_y_se_audita(client):
    created = create_ticket(client)

    response = client.patch(
        f"/tickets/{created['id']}/status", json={"status": "open"}
    )

    assert response.status_code == 200
    assert audit_rows(created["id"]) == [(created["id"], "open", "open")]


def test_ca03_3_id_inexistente_devuelve_404_sin_auditar(client):
    response = client.patch("/tickets/999999/status", json={"status": "resolved"})

    assert response.status_code == 404
    assert audit_rows() == []


@pytest.mark.parametrize("ticket_id", ["0", "-1"])
def test_id_cero_o_negativo_devuelve_404_sin_auditar(client, ticket_id):
    response = client.patch(f"/tickets/{ticket_id}/status", json={"status": "open"})

    assert response.status_code == 404
    assert audit_rows() == []


@pytest.mark.parametrize(
    "body",
    [
        {"status": "closed"},
        {"status": ""},
        {"status": "OPEN"},
        {"status": None},
        {"status": 1},
        {},
        {"estado": "resolved"},
        ["resolved"],
        None,
    ],
)
def test_ca03_4_estado_invalido_o_ausente_devuelve_422_sin_cambios(client, body):
    created = create_ticket(client)

    response = client.patch(f"/tickets/{created['id']}/status", json=body)

    assert response.status_code == 422
    assert client.get(f"/tickets/{created['id']}").json()["status"] == "open"
    assert audit_rows() == []


def test_id_no_entero_devuelve_422(client):
    response = client.patch("/tickets/abc/status", json={"status": "open"})

    assert response.status_code == 422


def test_body_no_json_devuelve_422(client):
    created = create_ticket(client)

    response = client.patch(
        f"/tickets/{created['id']}/status",
        content=b"no es json",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert audit_rows() == []


def test_ca03_5_valor_con_sql_se_rechaza_y_no_altera_la_base(client):
    created = create_ticket(client)
    payload = {"status": "open'; DROP TABLE tickets; --"}

    response = client.patch(f"/tickets/{created['id']}/status", json=payload)

    assert response.status_code == 422
    assert client.get("/tickets").json() == [created]
    assert audit_rows() == []


def test_ca03_6_errores_no_exponen_trazas_ni_sql(client):
    created = create_ticket(client)

    not_found = client.patch("/tickets/999999/status", json={"status": "open"})
    invalid = client.patch(
        f"/tickets/{created['id']}/status", json={"status": "closed"}
    )

    for response in (not_found, invalid):
        text = response.text
        assert "Traceback" not in text
        assert "UPDATE" not in text
        assert "INSERT" not in text
        assert "SELECT" not in text
        assert "sqlite" not in text.lower()


def test_fallo_al_auditar_revierte_la_actualizacion_del_ticket(client):
    created = create_ticket(client)
    with closing(sqlite3.connect(os.environ["TICKET_DB"])) as conn, conn:
        conn.execute(
            "CREATE TRIGGER fallo_auditoria BEFORE INSERT ON audit "
            "BEGIN SELECT RAISE(ABORT, 'fallo forzado'); END"
        )

    with pytest.raises(sqlite3.Error):
        client.patch(f"/tickets/{created['id']}/status", json={"status": "resolved"})

    assert client.get(f"/tickets/{created['id']}").json()["status"] == "open"
    assert audit_rows() == []
