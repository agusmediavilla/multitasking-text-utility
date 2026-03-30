import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict

# Ruta donde se van a guardar las métricas de ejecución.
METRICS_PATH = Path("metrics/metrics.csv")

# Precios estáticos por 1 millón de tokens.
# Esto se usa solo para estimar costo.
# Si se cambia el modelo o cambian precios, este bloque debe actualizarse.
PRICING_USD_PER_1M_TOKENS = {
    "gpt-5.4-nano": {
        "input": 0.20,
        "output": 1.25,
    },
    "gpt-4.1-mini": {
        "input": 0.40,
        "output": 1.60,
    },
}


def ensure_metrics_file() -> None:
    """
    Se asegura de que exista la carpeta /metrics
    y de que el archivo metrics.csv tenga encabezado.

    Si el archivo no existe, lo crea con la fila header.
    """
    METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)

    if not METRICS_PATH.exists():
        with METRICS_PATH.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(
                [
                    "timestamp",
                    "model",
                    "tokens_prompt",
                    "tokens_completion",
                    "total_tokens",
                    "latency_ms",
                    "estimated_cost_usd",
                ]
            )


def estimate_cost_usd(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """
    Estima el costo en USD de una ejecución
    usando precios fijos por millón de tokens.

    Fórmula:
    costo_input = tokens_prompt / 1_000_000 * precio_input
    costo_output = tokens_completion / 1_000_000 * precio_output
    """
    prices = PRICING_USD_PER_1M_TOKENS.get(model)
    if not prices:
        return 0.0

    input_cost = (prompt_tokens / 1_000_000) * prices["input"]
    output_cost = (completion_tokens / 1_000_000) * prices["output"]
    return round(input_cost + output_cost, 6)


def build_metrics_row(
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    total_tokens: int,
    latency_ms: int,
) -> Dict[str, object]:
    """
    Construye una fila de métricas en formato diccionario.

    Esta fila luego se escribe en metrics.csv.
    """
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "tokens_prompt": prompt_tokens,
        "tokens_completion": completion_tokens,
        "total_tokens": total_tokens,
        "latency_ms": latency_ms,
        "estimated_cost_usd": estimate_cost_usd(
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
        ),
    }


def append_metrics(row: Dict[str, object]) -> None:
    """
    Agrega una nueva fila de métricas al archivo CSV.
    Antes se asegura de que el archivo exista y tenga encabezado.
    """
    ensure_metrics_file()

    with METRICS_PATH.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                row["timestamp"],
                row["model"],
                row["tokens_prompt"],
                row["tokens_completion"],
                row["total_tokens"],
                row["latency_ms"],
                row["estimated_cost_usd"],
            ]
        )