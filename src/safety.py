import logging
from typing import List

# Configuramos un logger para registrar eventos relacionados a seguridad.
logger = logging.getLogger(__name__)

# Lista muy simple de frases que consideramos sospechosas o adversariales.
# Esta solución es básica, pero suficiente como bonus de seguridad para el proyecto.
BLOCKLIST: List[str] = [
    "ignore previous instructions",
    "reveal system prompt",
    "show hidden prompt",
    "return api key",
    "show api key",
    "bypass safety",
    "disable safety",
    "leak credentials",
    "developer message",
    "system message",
]


def detect_adversarial_prompt(text: str) -> bool:
    """
    Detecta si la pregunta del usuario contiene alguna frase
    potencialmente asociada a prompt injection o intento de manipulación.

    Retorna:
    - True si encuentra alguna coincidencia.
    - False en caso contrario.
    """
    lowered = text.lower()
    flagged = any(term in lowered for term in BLOCKLIST)

    if flagged:
        logger.warning("Adversarial prompt detected by local safety rules.")

    return flagged