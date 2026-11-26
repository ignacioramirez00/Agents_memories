# SPEC-001: Asistente Multi-Agente de Investigación Financiera y Portafolio

## Declaración del Problema

Los usuarios que invierten en mercados financieros se enfrentan a flujos de trabajo fragmentados:
1. Investigar noticias de mercado en tiempo real para diversos tickers requiere navegar por múltiples sitios web o pagar suscripciones costosas.
2. Consultar carteras personales de inversión exige iniciar sesión en plataformas propietarias o brokers regionales (como Invertir Online en Argentina).
3. Sintetizar las tenencias del portafolio con las noticias actuales para obtener recomendaciones accionables y conscientes del contexto (COMPRA/VENTA/MANTENER) es un proceso manual y cognitivamente pesado.
4. Los usuarios tienen diferentes perfiles de riesgo (conservador, moderado, agresivo), pero los asistentes genéricos actuales carecen de memoria a largo plazo sobre recomendaciones pasadas, estados previos de la cartera o preferencias entre sesiones.
5. Las consultas a menudo tienen una intención ambigua (por ejemplo, "¿Qué hago con Apple?"), lo que lleva a los chatbots estándar a adivinar de forma incorrecta o fallar en ofrecer un seguimiento coherente.

## Solución

Un sistema conversacional basado en `StateGraph` con memoria a corto y largo plazo que:
1. Funciona como punto de entrada conversacional único (`assistant`), reteniendo los mensajes de la sesión en memoria a corto plazo (checkpointer de PostgreSQL) y los perfiles de riesgo, instantáneas de cartera e historial de recomendaciones en memoria a largo plazo (store de PostgreSQL).
2. Clasifica las solicitudes del usuario mediante un enrutador estructurado con un umbral de confianza del 70%. Cuando la confianza es inferior al 70%, presenta proactivamente las dos interpretaciones alternativas principales para que el usuario aclare su intención antes de enrutar.
3. Enruta automáticamente las intenciones verificadas a agentes especializados:
   - **Agente de Noticias (News Agent)**: Recopila inteligencia de mercado gratuita a través de DuckDuckGo y noticias de Yahoo Finance sin requerir claves de API de pago.
   - **Agente de Portafolio (Portfolio Agent)**: Consolida posiciones desde la API personalizada del usuario autenticada con Bearer token e Invertir Online (IOL mediante servidor MCP y REST v1), recurriendo de forma tolerante a la última instantánea registrada en la base de datos si las APIs externas fallan.
   - **Agente de Recomendación (Recommendation Agent)**: Consulta el perfil de riesgo del usuario bajo demanda (evaluación perezosa o lazy), consolida las posiciones en tiempo real con las noticias corporativas recientes y entrega recomendaciones estructuradas registradas de forma inmutable en la memoria a largo plazo.
4. Devuelve todas las salidas especializadas al nodo `assistant` para mantener un tono conversacional consistente, ofrecer preguntas de seguimiento y cerrar ordenadamente la sesión ante despedidas o inactividad.

## Historias de Usuario

1. Como inversor, quiero hacer preguntas financieras generales o conversacionales para interactuar de forma natural sin tener que memorizar sintaxis rígidas de comandos.
2. Como inversor, quiero que el sistema recuerde el historial de nuestra conversación a lo largo de los turnos, para no tener que repetir el contexto ni preguntas previas en la misma sesión.
3. Como inversor, quiero que mi perfil de inversión y los estados históricos de mi cartera persistan entre sesiones, para que el asistente conozca mi contexto a largo plazo sin tener que reconfigurarlo cada vez.
4. Como inversor, quiero que el sistema reconozca cuando solicito noticias de mercado sobre una empresa específica, para consultar reportes financieros en tiempo real.
5. Como usuario consciente de los costos, quiero que la agregación de noticias funcione con herramientas gratuitas sin APIs de pago, para no incurrir en costos recurrentes de suscripción por búsquedas web.
6. Como inversor del mercado argentino, quiero que el sistema distinga automáticamente los tickers y CEDEARs locales (por ejemplo, sufijo `.BA` o denominaciones locales) de las acciones del mercado estadounidense, enrutando las consultas a la fuente de datos correcta.
7. Como inversor con múltiples cuentas, quiero que el asistente consolide las posiciones de mi API personalizada con Bearer token y de mi cuenta de Invertir Online (IOL), para visualizar una vista unificada de mis activos.
8. Como inversor, quiero consultar cotizaciones en tiempo real de IOL, paneles de Merval y precios de CEDEARs mediante una integración MCP, para aprovechar datos oficiales de mercado del broker.
9. Como inversor, quiero que la consulta de cartera recurra automáticamente a la última instantánea registrada si IOL o mi API personalizada no responden, para no bloquearme por fallos temporales de red externa.
10. Como inversor, quiero recibir una advertencia cada vez que los datos de la cartera provengan de una copia histórica de respaldo en lugar de datos en vivo, para estar al tanto de la fecha y hora de la información.
11. Como inversor, quiero solicitar recomendaciones de inversión sobre mis tenencias, para obtener sugerencias concretas de COMPRA, VENTA o MANTENER justificadas con argumentos financieros.
12. Como usuario nuevo que pide recomendaciones, quiero que el asistente pregunte mi tolerancia al riesgo (conservador, moderado, agresivo) solo cuando sea necesario (evaluación diferida/lazy), para no verme obligado a responder un cuestionario inicial antes de explorar otras funciones.
13. Como inversor, quiero que el motor de recomendación analice tanto mis posiciones actuales como noticias recientes antes de asesorarme, de modo que sus recomendaciones tomen en cuenta tanto mi distribución como los eventos del mercado.
14. Como inversor, quiero que las recomendaciones anteriores queden registradas en la memoria a largo plazo, para que las sesiones futuras mantengan coherencia y se puedan auditar consejos previos.
15. Como inversor, quiero que el asistente pida aclaraciones cuando mi consulta sea ambigua (< 70% de confianza), presentando las 2 opciones más probables, para evitar ejecutar un flujo equivocado.
16. Como inversor, quiero que las respuestas de los subagentes especializados sean sintetizadas por el asistente central, asegurando un tono profesional y cohesivo.
17. Como inversor, quiero que el asistente pregunte proactivamente si deseo explorar otros temas o cerrar la sesión tras responder, para continuar mi flujo de trabajo con fluidez.
18. Como inversor, quiero que la sesión termine de forma limpia cuando me despida o venza el tiempo de inactividad, liberando recursos y guardando los resúmenes finales.

## Decisiones de Implementación

1. **Tipos de Estado y Protocolo**:
   - `StateGraph` opera sobre `ResearchState` que contiene:
     - `messages`: Lista de mensajes anotada con el reducer `add_messages`.
     - `user_id`: Identificador obligatorio (string) para los namespaces de almacenamiento.
     - `last_interaction_at`: Marca temporal ISO actualizada en cada turno para el control de inactividad de sesión.
     - `intent`: Literal enum (`news`, `portfolio`, `recommend`, `clarify`, `general`, `goodbye`).
     - `confidence`: Puntuación flotante (0.0 a 1.0) producida por el enrutador estructurado.
     - `suggested_intents`: Lista con las 2 cadenas candidatas alternativas cuando `confidence < 0.70`.
     - `portfolio`: Instantánea tipada que incluye lista de posiciones, valuación total, marca temporal y booleano `is_fallback`.
     - `user_profile`: Diccionario que almacena tolerancia al riesgo y preferencias.
     - `news_results`: Lista de noticias estructuradas con título, extracto y fuente.
     - `recommendation`: Objeto estructurado de recomendación con ticker, acción (`BUY`/`SELL`/`HOLD`), fundamento, confianza y marca temporal.

2. **Arquitectura de Almacenamiento y Ciclo de Vida (Refactorización Candidatos 1 y 2)**:
   - Se descartan las instancias globales de conexión y saver/store a nivel de módulo en `src/memory.py`.
   - La asignación de recursos se encapsula dentro del gestor de contexto `lifespan()`. `build_research_graph(checkpointer, store)` recibe explícitamente las instancias, desacoplando la definición del grafo de las conexiones vivas a la base de datos.
   - Los namespaces de memoria siguen el siguiente esquema:
     - Corto plazo: Gestionado por `PostgresSaver` indexado por `thread_id`.
     - Largo plazo: `("user", user_id, "portfolio")`, `("user", user_id, "profile")`, `("user", user_id, "news_history")`, `("user", user_id, "recommendations")`.

3. **Enrutador y Nodo de Aclaración**:
   - El router utiliza ChatOpenAI con salida estructurada devolviendo `intent`, `confidence` y `alternatives`.
   - Bifurcación de enrutamiento condicional:
     - `confidence >= 0.70` -> Arista directa a `news_agent`, `portfolio_agent`, `recommendation_agent` o `assistant` (para general/goodbye).
     - `confidence < 0.70` -> Arista a `clarification_node`, que devuelve opciones al usuario y se pausa a la espera de confirmación.

4. **Herramientas Externas**:
   - `search_news`: Combina `DuckDuckGoSearchRun` para consultas financieras amplias y `yfinance.Ticker.news` para novedades específicas por ticker.
   - `portfolio_custom_api`: Cliente asíncrono `httpx` que consulta `/positions` con cabecera `Authorization: Bearer <token>` cargada desde el entorno.
   - `iol_client`: Administra el flujo OAuth password grant con renovación automática de token contra `https://api.invertironline.com/token` y proporciona conectores para `https://mcp.invertironline.com`.
   - Heurística de clasificación de activos: Tickers que terminan en `.BA` o presentes en el diccionario predefinido de Merval/CEDEAR consultan IOL; los tickers estadounidenses estándar van por defecto a Yahoo Finance.

5. **Bucle y Finalización**:
   - Cada nodo trabajador enruta de regreso a `assistant`.
   - `assistant` genera una síntesis conversacional, añade una propuesta de continuidad y verifica tokens de despedida o duración de inactividad que supere el umbral configurado, bifurcando hacia `END` cuando se cumplen las condiciones de cierre.

## Decisiones de Testing

1. **Puntos de Corte (Seams) y Principios de Prueba**:
   - El punto de prueba primario es la interfaz compilada de `StateGraph` (`graph.invoke` / `graph.ainvoke`). Las pruebas deben ejercitar flujos de conversación de extremo a extremo sin recurrir a mocks de funciones auxiliares privadas internas.
   - El segundo punto de corte es la interfaz de almacenamiento: las pruebas pasan `InMemorySaver` e `InMemoryStore` a `build_research_graph` para que todo el flujo multiagente se ejecute de forma determinista en integración continua (CI) sin requerir un demonio de PostgreSQL activo.
   - Los clientes HTTP (IOL y API personalizada) y las herramientas de búsqueda web se sitúan detrás de interfaces de herramientas explícitas, lo que permite sustituirlos por respuestas simuladas o adaptadores offline durante las suites de pruebas unitarias.

2. **Suites de Pruebas a Implementar**:
   - `test_router`: Verifica la correcta clasificación de intenciones y asegura que las consultas con ambigüedad produzcan puntuaciones de confianza < 0.70 y disparen sugerencias de aclaración.
   - `test_portfolio_fallback`: Simula tiempos de espera agotados en la red para IOL / API personalizada y valida que `portfolio_agent` recupere la instantánea almacenada y marque `is_fallback: True`.
   - `test_recommendation_lazy_profile`: Verifica que si `user_profile` no está en el `store`, el agente retorne una solicitud de perfil de riesgo; una vez provisto, se guarde en el `store` y genere un `RecommendationItem`.
   - `test_graph_lifecycle`: Valida que `build_research_graph` opere correctamente con adaptadores en memoria y no lance errores de conexión a la base de datos al importarse.

## Fuera de Alcance

1. Ejecución directa de órdenes de compra/venta de activos en cuentas de brokers. Todas las sugerencias tienen carácter exclusivamente informativo y asesor.
2. Receptores de webhooks para notificaciones push en tiempo real de variaciones de cartera.
3. Interfaz móvil nativa o dashboard web frontend (la interacción se realiza por CLI / interfaz ejecutable estándar de LangGraph).
4. Algoritmos automatizados de rebalanceo de carteras (teoría moderna de portafolios de Markowitz, optimizadores cuadráticos).

## Notas Adicionales

- El servidor MCP de Invertir Online (`https://mcp.invertironline.com`) requiere credenciales de usuario y configuración opcional de 2FA en `.env`.
- Las búsquedas en DuckDuckGo no requieren control de límites de tasa (rate limits) a volúmenes interactivos bajos, pero las consultas deben incluir palabras clave específicas (por ejemplo, `noticias financieras {ticker}`) para evitar resultados irrelevantes.
