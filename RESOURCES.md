# LangGraph (agentes con memoria) Resources

## Knowledge

- [Docs oficiales: Graph API overview (LangGraph, Python)](https://docs.langchain.com/oss/python/langgraph/graph-api)
  Fuente primaria para State, nodos, aristas, reducers (`operator.add`, `add_messages`), `START`/`END`, `compile()` e `invoke()`. Use for: cualquier duda de sintaxis o semántica del grafo. Verificado contra langgraph 1.2.22 (la versión de este repo).
- [Docs oficiales: Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
  Checkpointers (`InMemorySaver` en `langgraph.checkpoint.memory`, `PostgresSaver`), threads y `{"configurable": {"thread_id": ...}}`. Use for: memoria a corto plazo, retomar investigaciones.
- [Docs oficiales: Memory (add-memory)](https://docs.langchain.com/oss/python/langgraph/add-memory)
  Guía práctica de memoria a corto plazo (checkpointer) y largo plazo (store), con búsqueda semántica y gestión de mensajes (trim/summarize). Use for: lecciones 2–4.
- [Docs oficiales: Stores](https://docs.langchain.com/oss/python/langgraph/stores)
  `InMemoryStore`/`PostgresStore`, namespaces, `store.put`/`store.search`, índice semántico (`index={"embed", "dims", "fields"}`), acceso desde nodos vía `runtime.store`. Use for: memoria a largo plazo y búsqueda vectorial.
- [Curso gratuito: LangChain Academy — Foundation: Introduction to LangGraph](https://academy.langchain.com/courses/intro-to-langgraph)
  El mejor recorrido en video (gratis) por estado, nodos, aristas, memoria y human-in-the-loop. Use for: fuente principal recomendada para ver junto a las lecciones.
- [Repo: langchain-ai/langchain-academy (notebooks del curso)](https://github.com/langchain-ai/langchain-academy)
  Notebooks ejecutables del curso. Use for: practicar con código del curso.
- [Repo: langchain-ai/langgraph](https://github.com/langchain-ai/langgraph)
  Código fuente y releases. Use for: confirmar cambios de API entre versiones (la API cambia seguido).

- [psycopg 3 — Connection pools](https://www.psycopg.org/psycopg3/docs/advanced/pool.html)
  Fuente primaria del `ConnectionPool`/`AsyncConnectionPool`: `open`/`close`, `min_size`/`max_size`, `wait()` al arrancar, `check_connection`, ejemplo de lifespan con FastAPI. Use for: arranque, tamaño del pool y producción. (El docstring de `open()` en psycopg-pool 3.3.3 dice que un pool cerrado no se reabre.)
- [psycopg 3 — Prepared statements](https://www.psycopg.org/psycopg3/docs/advanced/prepare.html)
  Semántica de `prepare_threshold` (`None` desactiva; `0` prepara desde la primera ejecución, verificado en `psycopg/_preparing.py`) y compatibilidad con PgBouncer. Use for: kwargs de conexión.
- [README de langgraph-checkpoint-postgres](https://github.com/langchain-ai/langgraph/blob/main/libs/checkpoint-postgres/README.md)
  Kwargs obligatorios (`autocommit=True`, `row_factory=dict_row`), `setup()` y uso async. Use for: configurar el checkpointer. No muestra `ConnectionPool` ni `prepare_threshold`.
- [Fuente: checkpoint-postgres (`checkpoint/postgres/base.py`, `store/postgres/base.py`)](https://github.com/langchain-ai/langgraph/tree/main/libs/checkpoint-postgres/langgraph)
  Listas `MIGRATIONS`/`VECTOR_MIGRATIONS` (qué tablas crea `setup()`), `delete_thread`/`prune`, `PostgresIndexConfig`. Use for: lo que las docs no detallan. Verificado contra 3.2.1 instalado.

## Wisdom (Communities)

- [LangChain Forum — categoría LangGraph](https://forum.langchain.com/c/oss-product-help-lc-and-lg/langgraph/13)
  Foro oficial moderado por el equipo de LangChain; hay hilos de checkpointers, Postgres y una categoría de LangChain Academy. Use for: preguntas de diseño de memoria y errores raros.
- [r/LangChain](https://www.reddit.com/r/LangChain/)
  Comunidad grande de practicantes. Use for: comparar arquitecturas de agentes y experiencias en producción (verificar siempre contra docs).

## Gaps

- Falta una fuente de alta calidad específica sobre diseño de agentes financieros (noticias + fundamentos + técnico) con LangGraph. Buscar cuando lleguemos a la lección del agente completo.
- `PostgresStore` con índice vectorial (pgvector): la página de Stores no muestra su configuración. Parcialmente cubierto: la fuente (`store/postgres/base.py`) define `PostgresIndexConfig` (`dims`, `embed`, `fields`, `ann_index_config`) y `VECTOR_MIGRATIONS`; falta un ejemplo oficial de punta a punta.
