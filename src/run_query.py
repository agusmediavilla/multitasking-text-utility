import argparse
import json
import logging
import os

from dotenv import load_dotenv
from openai import OpenAI

from src.core import DEFAULT_MODEL, query_model


def configure_logging() -> None:
    """
    Configura el formato básico de logs del proyecto.
    Esto ayuda a entender qué pasó en cada ejecución.
    """
    logging.basicConfig(
        level=logging.WARNING,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


def parse_args() -> argparse.Namespace:
    """
    Define y parsea los argumentos de línea de comandos.

    En este proyecto esperamos un único argumento posicional:
    la pregunta del usuario.
    """
    parser = argparse.ArgumentParser(
        description="Run the Multitasking Text Utility with a user question."
    )
    parser.add_argument(
        "question",
        type=str,
        help="Customer support question to send to the model.",
    )
    return parser.parse_args()


def main() -> None:
    """
    Punto de entrada del script.

    Flujo:
    1. Configura logs.
    2. Carga variables de entorno desde .env.
    3. Lee la pregunta.
    4. Busca OPENAI_API_KEY.
    5. Crea cliente OpenAI.
    6. Llama a la lógica central.
    7. Imprime el JSON final.
    """
    configure_logging()
    load_dotenv()

    args = parse_args()

    # Leemos la API key desde variable de entorno.
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "OPENAI_API_KEY is not set. Create a .env file based on .env.example."
        )

    # Inicializamos cliente de OpenAI.
    client = OpenAI(api_key=api_key)

    # Ejecutamos la consulta principal.
    result, _metrics = query_model(
        client=client,
        user_question=args.question,
        model=DEFAULT_MODEL,
    )

    # Imprimimos solamente el JSON final.
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()