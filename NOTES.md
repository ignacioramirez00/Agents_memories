# Notas del profesor

## Preferencias del alumno
- Todo en **español** (lecciones, referencias, quizzes). Los nombres de API quedan en inglés (`StateGraph`, `thread_id`...).
- Lecciones de **10 minutos como máximo**. Una sola victoria tangible por lección.
- Nivel: **AI engineer**. Ya hace llamadas a LLMs y programa bien en Python. No explicar qué es un LLM, un prompt ni tipado básico.
- Anclar **cada ejemplo** en su agente de tesis de inversión: noticias, análisis fundamental, análisis técnico, redacción de tesis.

## Estado del repo (al 2026-11-19)
- langgraph 1.2.22, langchain-core 1.8.2, langchain-openai (OpenAI), Postgres vía `PostgresSaver` + `PostgresStore` (`src/memory.py`, con lifespan).
- `src/graph/state.py`: `ResearchState` (TypedDict, `total=False`) con `messages: Annotated[list[AnyMessage], add_messages]`.
- `src/graph/builder.py`: grafo de 1 nodo placeholder (`assistant`), compilado con checkpointer y store. `main.py` ya arma `{"configurable": {"thread_id": ...}}` pero todavía no invoca.
- No modificar su código salvo que lo pida. Los snippets de las lecciones se prueban con `.venv/Scripts/python.exe`.

- Su DB `investment_db` tiene las 6 tablas de `setup()` (vacías, ~24K) y **no** `store_vectors`: `PostgresStore(pool)` sin `index=`.
- **Decisión (2026-11-19): no se usa Streamlit.** El objetivo es un backend robusto para conectar el agente desde WhatsApp o Telegram (webhooks). Anclar lecciones en servidor API (FastAPI), `thread_id` por chat, async y lifespan del servidor. `streamlit` ya se quitó de `pyproject.toml`/`uv.lock` y del README (2026-11-19).
- Riesgos detectados en L2 (no corregidos, decide él): pool global no reabrible tras `close()` (relevante en recargas del servidor), `init_storage` traga errores, `async_lifespan` con saver sync (`ainvoke` → NotImplementedError), falta `row_factory=dict_row`, fallback de credenciales en `config.py`.

## Componentes
- `assets/style.css`: estilo Tufte compartido (sidenotes `.sidenote`, `.callout`, `.callout.warn`, `.win`, `.roadmap`, `.lifecycle` secuencia numerada con `.key`/`.missing` y `.where`, `.checklist`, `.cols-2`, `.compact` para hojas imprimibles de una página).
- `assets/quiz.js`: quiz declarativo. Ver comentario al inicio del archivo.

## Lecciones
- L1 `0001-anatomia-de-un-grafo`: estado, nodos, aristas, reducers.
- L2 `0002-arranque-y-pool` (pedida por él): secuencia de arranque de su repo, 6 tablas, pool y kwargs, sync/async, checklist. Referencia: `reference/arranque-postgres.html`.

## Ideas para próximas lecciones
- L3: checkpointer + threads. Victoria: retomar la tesis de AAPL en un segundo `invoke` con el mismo `thread_id` y ver crecer `checkpoints`/`checkpoint_blobs` (mini reto de L2). Usar `get_state`/`get_state_history`.
- Repasar (spacing) en L3: kwargs del pool / qué tabla guarda qué, y reducers.
- Lección de búsqueda semántica: partir de la tabla `store_vectors` ausente.
