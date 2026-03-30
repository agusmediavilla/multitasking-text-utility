import json
import logging
import time
from pathlib import Path
from typing import Any, Dict, Tuple

from openai import OpenAI

from src.metrics import append_metrics, build_metrics_row
from src.safety import detect_adversarial_prompt
from src.schema import safe_fallback_response, validate_response_schema

# Logger del módulo.
logger = logging.getLogger(__name__)

# Ruta del prompt principal.
PROMPT_PATH = Path("prompts/main_prompt.md")

# Modelo por defecto optimizado para bajo costo.
DEFAULT_MODEL = "gpt-5.4-nano"


def load_prompt() -> str:
    """
    Lee y devuelve el contenido del prompt principal.
    Esto nos permite separar instrucciones del código.
    """
    return PROMPT_PATH.read_text(encoding="utf-8")


def query_model(
    client: OpenAI,
    user_question: str,
    model: str = DEFAULT_MODEL,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Función central del proyecto.

    Flujo:
    1. Revisa si el prompt parece adversarial.
    2. Si es adversarial, devuelve fallback seguro y registra métricas locales.
    3. Si no lo es, carga el prompt del sistema.
    4. Llama a OpenAI.
    5. Mide latencia.
    6. Parsea la respuesta JSON.
    7. Valida el esquema.
    8. Construye y guarda métricas.
    9. Devuelve resultado + métricas.
    """

    # Paso 1: detección simple de prompt adversarial.
    if detect_adversarial_prompt(user_question):
        logger.info("Using local fallback response due to safety detection.")

        # Si detectamos intento sospechoso, no consultamos al modelo.
        fallback = safe_fallback_response()

        # Igual registramos una fila de métricas para dejar trazabilidad.
        metrics_row = build_metrics_row(
            model="safety_local_fallback",
            prompt_tokens=0,
            completion_tokens=0,
            total_tokens=0,
            latency_ms=0,
        )
        append_metrics(metrics_row)
        return fallback, metrics_row

    # Paso 2: leer el prompt del sistema desde archivo.
    system_prompt = load_prompt()

    logger.info("Sending request to OpenAI API with model=%s", model)

    # Paso 3: medir tiempo antes de la llamada.
    start = time.perf_counter()

    # Paso 4: llamada a OpenAI.
    # Usamos response_format json_object para forzar salida JSON válida.
    response = client.chat.completions.create(
    model=model,
    temperature=0.1,
    max_completion_tokens=120,
    response_format={"type": "json_object"},
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_question},
    ],
)

    # Paso 5: calcular latencia total de la consulta.
    latency_ms = int((time.perf_counter() - start) * 1000)

    # Paso 6: obtener contenido y convertirlo desde texto JSON a dict.
    raw_content = response.choices[0].message.content
    parsed = json.loads(raw_content)

    # Paso 7: validar que el JSON cumpla exactamente el esquema esperado.
    if not validate_response_schema(parsed):
        raise ValueError("Model response does not match the required JSON schema.")

    # Paso 8: extraer métricas de uso desde la respuesta de OpenAI.
    usage = response.usage
    metrics_row = build_metrics_row(
        model=model,
        prompt_tokens=usage.prompt_tokens,
        completion_tokens=usage.completion_tokens,
        total_tokens=usage.total_tokens,
        latency_ms=latency_ms,
    )

    # Guardar métricas en el CSV.
    append_metrics(metrics_row)

    logger.info(
        "Execution completed. prompt_tokens=%s completion_tokens=%s total_tokens=%s latency_ms=%s",
        usage.prompt_tokens,
        usage.completion_tokens,
        usage.total_tokens,
        latency_ms,
    )

    # Retornamos tanto el resultado estructurado como las métricas.
    return parsed, metrics_row