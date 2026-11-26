"""Punto de entrada principal para AI Investment Research Assistant."""

import logging
from src.memory import lifespan
from src.graph.builder import build_research_graph

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def main():
    logger.info("Iniciando aplicación con gestión de ciclo de vida (lifespan)...")

    # El bloque lifespan se encarga de:
    # 1. STARTUP: Abrir pool de Postgres y ejecutar .setup() en checkpointer y store
    # 2. EJECUCIÓN: Compilar y correr el grafo con dependencias inyectadas
    # 3. TEARDOWN: Cerrar el pool de Postgres de forma segura al finalizar o si hay error
    with lifespan() as resources:
        graph = build_research_graph(
            checkpointer=resources.get("checkpointer"),
            store=resources.get("store"),
        )
        logger.info("Grafo de LangGraph compilado con éxito.")

        config = {
            "configurable": {
                "thread_id": "investigacion-apple-001"
            }
        }

        print("\n" + "=" * 60)
        print("AI Investment Research Assistant listo dentro del ciclo de vida (lifespan).")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
