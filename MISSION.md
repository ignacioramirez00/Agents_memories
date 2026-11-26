# Mission: Flujo completo de un agente con LangGraph (memoria, búsqueda vectorial y más)

## Why
Construir mi **agente de inversión** (AI Investment Research Assistant): un agente que consulta portales de noticias, analiza fundamentos y análisis técnico, y redacta tesis de inversión que recuerda y actualiza entre conversaciones. Para eso necesito dominar el flujo completo de LangGraph, no solo hacer llamadas sueltas al LLM.

## Success looks like
- Leo y escribo un `StateGraph` de varios nodos y predigo cómo fluye y se fusiona el estado (reducers incluidos).
- Retomo una investigación por `thread_id` usando un checkpointer (memoria a corto plazo), en Postgres.
- Guardo y recupero preferencias y criterios del inversor en el `Store` (memoria a largo plazo), con namespaces bien diseñados.
- Recupero tesis o notas pasadas por búsqueda semántica (vectorial) en el `Store`.
- Uso tools y aristas condicionales (patrón ReAct) para enrutar entre noticias, fundamentos y técnico.
- Ensamblo el agente de tesis de inversión de punta a punta en este repo.

## Constraints
- Lecciones en español, de **10 minutos como máximo** cada una.
- Ya soy AI engineer: hago llamadas a LLMs y programo bien en Python. Saltar lo básico de LLMs.
- Stack del proyecto: LangGraph 1.x, LangChain, OpenAI, Postgres (`PostgresSaver` + `PostgresStore`), Pydantic. **Sin Streamlit**: el objetivo es un backend robusto (API + webhooks) para conectar el agente desde WhatsApp o Telegram.

## Out of scope
- Teoría financiera en sí (cómo valuar una empresa): el foco es la ingeniería del agente.
- LangGraph Platform / despliegue gestionado, por ahora.
- Fine-tuning o entrenamiento de modelos.
