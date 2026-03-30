from src.schema import safe_fallback_response, validate_response_schema


def test_validate_response_schema_ok():
    """
    Verifica que un ejemplo correcto pase la validación del esquema.
    """
    sample = {
        "answer": "You can reset your password from the recovery page.",
        "confidence": 0.93,
        "actions": ["Open password reset page", "Check your email"],
        "category": "account",
    }
    assert validate_response_schema(sample) is True


def test_validate_response_schema_missing_key():
    """
    Verifica que un JSON incompleto falle la validación.
    En este caso falta la clave 'category'.
    """
    sample = {
        "answer": "Missing fields example.",
        "confidence": 0.5,
        "actions": ["Do something"],
    }
    assert validate_response_schema(sample) is False


def test_safe_fallback_response_is_valid():
    """
    Verifica que la respuesta fallback de seguridad
    también respete el esquema esperado.
    """
    fallback = safe_fallback_response()
    assert validate_response_schema(fallback) is True