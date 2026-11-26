"""Constructor y compilador del grafo de investigación financiera multiagente."""

import datetime
from typing import Optional
from langchain_core.messages import AIMessage
from langgraph.graph import StateGraph, START, END

from src.graph.state import ResearchState
from src.graph.router import router_node, route_intent, clarification_node
from src.agents.news import news_agent_node
from src.agents.portfolio import portfolio_agent_node
from src.agents.recommendation import recommendation_agent_node


def assistant_node(state: ResearchState) -> dict:
    """Nodo central conversacional: coordina la síntesis, continuidad y cierre de sesión."""
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    intent = state.get("intent", "general")

    # Si la intención es despedida o cierre
    if intent == "goodbye":
        return {
            "last_interaction_at": now_iso,
            "messages": [
                AIMessage(
                    content="¡Hasta pronto! Tus datos de portafolio y recomendaciones quedan preservados en tu historial. Que tengas excelentes inversiones."
                )
            ],
        }

    # Si viene de una consulta general directa
    if intent == "general":
        return {
            "last_interaction_at": now_iso,
            "messages": [
                AIMessage(
                    content=(
                        "Hola. Soy tu asistente financiero integral. Puedo ayudarte con:\n"
                        "1. **Noticias de mercado**: Análisis en tiempo real de activos locales (BCBA/Merval) e internacionales.\n"
                        "2. **Gestión de portafolio**: Consolidación de tus posiciones desde brokers externos.\n"
                        "3. **Recomendaciones de inversión**: Asesoramiento de COMPRA/VENTA/MANTENER adaptado a tu tolerancia al riesgo.\n\n"
                        "¿Por dónde te gustaría comenzar hoy?"
                    )
                )
            ],
        }

    # Si viene de un subagente especializado (news, portfolio, recommendation), el subagente ya añadió su AIMessage
    return {
        "last_interaction_at": now_iso,
    }


def build_research_graph(checkpointer=None, store=None):
    """Construye y compila el StateGraph multiagente con memoria desacoplada.

    Permite inyectar checkpointer y store explícitos (por ejemplo, InMemorySaver
    e InMemoryStore para pruebas automatizadas, o PostgresSaver / AsyncPostgresSaver
    suministrados por el lifespan de producción).
    """
    builder = StateGraph(ResearchState)

    # Registro de nodos
    builder.add_node("router", router_node)
    builder.add_node("clarification_node", clarification_node)
    builder.add_node("news_agent", news_agent_node)
    builder.add_node("portfolio_agent", portfolio_agent_node)
    builder.add_node("recommendation_agent", recommendation_agent_node)
    builder.add_node("assistant", assistant_node)

    # Aristas y flujo
    builder.add_edge(START, "router")

    # Enrutamiento condicional desde el router
    builder.add_conditional_edges(
        "router",
        route_intent,
        {
            "news_agent": "news_agent",
            "portfolio_agent": "portfolio_agent",
            "recommendation_agent": "recommendation_agent",
            "clarification_node": "clarification_node",
            "assistant": "assistant",
        },
    )

    # El nodo de aclaración se pausa/termina a la espera de la aclaración del usuario
    builder.add_edge("clarification_node", END)

    # Los subagentes especializados siempre retornan al asistente central
    builder.add_edge("news_agent", "assistant")
    builder.add_edge("portfolio_agent", "assistant")
    builder.add_edge("recommendation_agent", "assistant")

    # El asistente finaliza el turno
    builder.add_edge("assistant", END)

    return builder.compile(checkpointer=checkpointer, store=store)
