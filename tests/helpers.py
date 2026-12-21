def valid_ticket(**overrides) -> dict:
    payload = {
        "title": "Impresora sin conexión",
        "description": "La impresora de planta 2 no responde.",
        "priority": "medium",
    }
    payload.update(overrides)
    return payload
