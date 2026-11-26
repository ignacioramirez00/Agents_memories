# Punto de partida: AI engineer con un esqueleto de LangGraph + Postgres, sin aprendizaje estructurado aún

El alumno es AI engineer, hace llamadas a LLMs (OpenAI vía `langchain-openai`) y programa bien en Python. Su repo ya tiene un `StateGraph` de un nodo placeholder con `ResearchState` (`TypedDict`, `messages` con `add_messages`), compilado con `PostgresSaver` + `PostgresStore` y un lifespan de pool; `main.py` arma un `thread_id` pero aún no invoca el grafo. Es decir: conoce la *forma* de las piezas (probablemente vía tutorial/IA), pero no hay evidencia de que pueda predecir cómo fluye y se fusiona el estado. Misión fijada en [[MISSION.md]]: agente de tesis de inversión con memoria corta/larga y búsqueda semántica.

## Evidence
- Declaración propia: AI engineer, Python decente, ya llama a LLMs.
- Código en `src/graph/state.py`, `src/graph/builder.py`, `src/memory.py` (langgraph 1.2.22).

## Implications
- No re-enseñar LLMs ni Python. Empezar por la semántica del estado (reducers, actualizaciones parciales) antes de memoria: es lo que el checkpointer persiste.
- Al llegar a memoria, mapear siempre `InMemorySaver`/`InMemoryStore` de los ejemplos a su `PostgresSaver`/`PostgresStore` real.
- Pendiente: confirmar con el resultado del quiz de la lección 1 si los reducers ya están dominados.
