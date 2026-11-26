## Qué construir
Establecer el esquema completo del estado de investigación financiera y desacoplar el constructor de `StateGraph` de las conexiones vivas a la base de datos, introduciendo un punto de corte (seam) de pruebas en memoria para que el grafo multiagente pueda ejecutarse y validarse de forma determinista en pruebas automatizadas.

## Criterios de aceptación
- [ ] `ResearchState` en `src/graph/state.py` define todos los campos requeridos (`messages`, `user_id`, `last_interaction_at`, `intent`, `confidence`, `suggested_intents`, `portfolio`, `user_profile`, `news_results`, `recommendation`).
- [ ] `build_research_graph` en `src/graph/builder.py` acepta parámetros explícitos de `checkpointer` y `store` sin recurrir a conexiones no gestionadas a nivel de módulo al importarse.
- [ ] El arnés de pruebas en `tests/test_graph_lifecycle.py` valida la compilación del grafo, ejecución y puntos de control (checkpoints) del estado utilizando `InMemorySaver` e `InMemoryStore`.

## Bloqueado por
Ninguno (puede comenzar de inmediato).
