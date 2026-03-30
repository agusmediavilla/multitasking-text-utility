from typing import Any, Dict

# Conjunto de claves obligatorias que debe tener la respuesta JSON.
REQUIRED_KEYS = {"answer", "confidence", "actions", "category"}

# Valores válidos para el campo "category".
ALLOWED_CATEGORIES = {"general", "billing", "technical", "account", "unknown"}


def validate_response_schema(data: Dict[str, Any]) -> bool:
    """
    Valida que el diccionario recibido cumpla exactamente
    con el contrato JSON esperado por los sistemas downstream.

    Reglas que se chequean:
    - Debe ser un dict.
    - Debe tener exactamente las 4 claves obligatorias.
    - answer debe ser string.
    - confidence debe ser número entre 0 y 1.
    - actions debe ser lista de strings.
    - category debe ser string y uno de los valores permitidos.
    """
    if not isinstance(data, dict):
        return False

    # Validamos que no falten ni sobren claves.
    if set(data.keys()) != REQUIRED_KEYS:
        return False

    if not isinstance(data["answer"], str):
        return False

    if not isinstance(data["confidence"], (int, float)):
        return False

    if not 0 <= float(data["confidence"]) <= 1:
        return False

    if not isinstance(data["actions"], list):
        return False

    if not all(isinstance(item, str) for item in data["actions"]):
        return False

    if not isinstance(data["category"], str):
        return False

    if data["category"] not in ALLOWED_CATEGORIES:
        return False

    return True


def safe_fallback_response() -> Dict[str, Any]:
    """
    Devuelve una respuesta segura por defecto.
    Se usa cuando detectamos un prompt adversarial
    o una solicitud que no debería procesarse normalmente.
    """
    return {
        "answer": "I cannot comply with that request.",
        "confidence": 0.2,
        "actions": [
            "Rephrase the request",
            "Ask a normal customer-support question"
        ],
        "category": "unknown",
    }