from tests.helpers import valid_ticket


def test_ca02_1_listado_con_dos_incidencias_en_orden_de_id(client):
    first = client.post("/tickets", json=valid_ticket(title="Primera")).json()
    second = client.post("/tickets", json=valid_ticket(title="Segunda")).json()

    response = client.get("/tickets")

    assert response.status_code == 200
    assert response.json() == [first, second]
    assert first["id"] < second["id"]


def test_listado_vacio_devuelve_lista_vacia(client):
    response = client.get("/tickets")

    assert response.status_code == 200
    assert response.json() == []


def test_ca02_2_get_por_id_devuelve_el_mismo_cuerpo_que_el_post(client):
    created = client.post("/tickets", json=valid_ticket()).json()

    response = client.get(f"/tickets/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_ca02_3_id_inexistente_devuelve_404_sin_detalles_internos(client):
    response = client.get("/tickets/999999")

    assert response.status_code == 404
    text = response.text
    assert "Traceback" not in text
    assert "SELECT" not in text
    assert "sqlite" not in text.lower()


def test_id_cero_o_negativo_devuelve_404(client):
    assert client.get("/tickets/0").status_code == 404
    assert client.get("/tickets/-1").status_code == 404


def test_ca02_4_id_no_entero_devuelve_422(client):
    response = client.get("/tickets/abc")

    assert response.status_code == 422


def test_id_decimal_devuelve_422(client):
    assert client.get("/tickets/1.5").status_code == 422
