import pytest

from tests.helpers import valid_ticket

SQL_INJECTION_TITLE = "'; DROP TABLE tickets; --"


def test_ca01_1_post_valido_devuelve_201_con_id_y_status_open(client):
    response = client.post("/tickets", json=valid_ticket())

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["status"] == "open"
    assert body["title"] == "Impresora sin conexión"
    assert body["description"] == "La impresora de planta 2 no responde."
    assert body["priority"] == "medium"
    assert body["created_at"]


@pytest.mark.parametrize("length, expected_status", [(120, 201), (121, 422)])
def test_ca01_2_limite_de_title(client, length, expected_status):
    response = client.post("/tickets", json=valid_ticket(title="a" * length))

    assert response.status_code == expected_status


@pytest.mark.parametrize("field", ["title", "description"])
@pytest.mark.parametrize("blank", ["   ", "\t\n"])
def test_ca01_3_solo_blancos_se_rechazan(client, field, blank):
    response = client.post("/tickets", json=valid_ticket(**{field: blank}))

    assert response.status_code == 422


@pytest.mark.parametrize(
    "description, expected_status",
    [("", 422), ("a" * 1001, 422), ("a" * 1000, 201)],
)
def test_ca01_4_limites_de_description(client, description, expected_status):
    response = client.post("/tickets", json=valid_ticket(description=description))

    assert response.status_code == expected_status


@pytest.mark.parametrize("priority", ["critical", "", "HIGH", None])
def test_ca01_5_priority_no_valida_se_rechaza(client, priority):
    response = client.post("/tickets", json=valid_ticket(priority=priority))

    assert response.status_code == 422


def test_ca01_5_priority_ausente_se_rechaza(client):
    payload = valid_ticket()
    del payload["priority"]

    response = client.post("/tickets", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize("missing", ["title", "description", "priority"])
def test_campo_obligatorio_ausente_devuelve_422(client, missing):
    payload = valid_ticket()
    del payload[missing]

    response = client.post("/tickets", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field, value",
    [("title", 12345), ("description", ["lista"]), ("priority", 1)],
)
def test_tipo_incorrecto_devuelve_422(client, field, value):
    response = client.post("/tickets", json=valid_ticket(**{field: value}))

    assert response.status_code == 422


def test_body_no_json_devuelve_422(client):
    response = client.post(
        "/tickets", content=b"no es json", headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422


def test_title_se_recorta_antes_de_almacenar(client):
    response = client.post("/tickets", json=valid_ticket(title="  Red caída  "))

    assert response.status_code == 201
    assert response.json()["title"] == "Red caída"


def test_longitud_se_evalua_tras_recortar_espacios(client):
    response = client.post("/tickets", json=valid_ticket(title=f"  {'a' * 120}  "))

    assert response.status_code == 201
    assert response.json()["title"] == "a" * 120


def test_ca01_6_tras_422_no_se_crea_registro(client):
    client.post("/tickets", json=valid_ticket(priority="critical"))
    client.post("/tickets", json=valid_ticket(title="   "))
    client.post("/tickets", json=valid_ticket(title="a" * 121))

    assert client.get("/tickets").json() == []


def test_ca03_5_inyeccion_sql_en_title_se_almacena_literal(client):
    created = client.post("/tickets", json=valid_ticket(title=SQL_INJECTION_TITLE))

    assert created.status_code == 201
    assert created.json()["title"] == SQL_INJECTION_TITLE
    listed = client.get("/tickets")
    assert listed.status_code == 200
    assert [t["title"] for t in listed.json()] == [SQL_INJECTION_TITLE]


def test_ca03_6_error_422_no_expone_trazas_ni_sql(client):
    response = client.post("/tickets", json=valid_ticket(title="   "))

    assert response.status_code == 422
    text = response.text
    assert "Traceback" not in text
    assert "SELECT" not in text
    assert "INSERT" not in text
    assert "sqlite" not in text.lower()


def test_422_no_devuelve_el_valor_rechazado(client):
    rejected = "Dato-Confidencial-" + "a" * 110

    response = client.post("/tickets", json=valid_ticket(title=rejected))

    assert response.status_code == 422
    assert rejected not in response.text
    assert "Dato-Confidencial" not in response.text
    errors = response.json()["detail"]
    assert errors
    assert all(set(error) == {"loc", "msg", "type"} for error in errors)
    assert errors[0]["loc"] == ["body", "title"]
