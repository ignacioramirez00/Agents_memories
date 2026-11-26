"""Integration tests for the full Multi-Agent Research StateGraph."""
import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore
from langchain_core.messages import HumanMessage
from src.graph.builder import build_research_graph
from src.graph.state import ResearchState


def test_full_graph_news_flow():
    """Valida el flujo completo de consulta de noticias a través del router y news_agent."""
    checkpointer = InMemorySaver()
    store = InMemoryStore()
    graph = build_research_graph(checkpointer=checkpointer, store=store)

    config = {"configurable": {"thread_id": "thread-news-001"}}
    state: ResearchState = {
        "user_id": "usr-test-1",
        "messages": [HumanMessage(content="¿Cuáles son las últimas noticias de YPF?")],
    }

    result = graph.invoke(state, config=config)

    assert result["intent"] == "news"
    assert result["news_results"] is not None
    assert len(result["news_results"]) > 0
    # Valida persistencia en store a largo plazo
    stored_news = list(store.search(("user", "usr-test-1", "news_history")))
    assert len(stored_news) >= 1


def test_full_graph_ambiguous_flow_routes_to_clarification():
    """Valida que una consulta ambigua (< 70% de confianza) se dirija al nodo de aclaración."""
    checkpointer = InMemorySaver()
    store = InMemoryStore()
    graph = build_research_graph(checkpointer=checkpointer, store=store)

    config = {"configurable": {"thread_id": "thread-clarify-001"}}
    state: ResearchState = {
        "user_id": "usr-test-2",
        "messages": [HumanMessage(content="¿Qué hago con Apple?")],
    }

    result = graph.invoke(state, config=config)

    assert result["intent"] == "clarify"
    last_msg = result["messages"][-1].content.lower()
    assert "¿te refieres a" in last_msg or "opciones" in last_msg or "aclara" in last_msg


def test_full_graph_portfolio_flow():
    """Valida el flujo de consulta de portafolio consolidado."""
    checkpointer = InMemorySaver()
    store = InMemoryStore()
    graph = build_research_graph(checkpointer=checkpointer, store=store)

    config = {"configurable": {"thread_id": "thread-portfolio-001"}}
    state: ResearchState = {
        "user_id": "usr-test-3",
        "messages": [HumanMessage(content="Quiero ver mi cartera y tenencias actuales")],
    }

    result = graph.invoke(state, config=config)

    assert result["intent"] == "portfolio"
    assert result["portfolio"] is not None
    assert "positions" in result["portfolio"]
    assert len(result["portfolio"]["positions"]) > 0


def test_full_graph_recommendation_lazy_flow():
    """Valida el flujo de recomendación con perfilado perezoso (onboarding)."""
    checkpointer = InMemorySaver()
    store = InMemoryStore()
    graph = build_research_graph(checkpointer=checkpointer, store=store)

    config = {"configurable": {"thread_id": "thread-rec-001"}}
    # Turno 1: Usuario nuevo sin perfil pide recomendación
    state: ResearchState = {
        "user_id": "usr-test-4",
        "messages": [HumanMessage(content="Recomendame qué hacer con AAPL")],
    }

    result1 = graph.invoke(state, config=config)
    assert result1["intent"] == "recommend"
    assert result1.get("recommendation") is None
    assert "tolerancia al riesgo" in result1["messages"][-1].content.lower()

    # Turno 2: Usuario responde con su perfil de riesgo
    state2: ResearchState = {
        "user_id": "usr-test-4",
        "messages": [HumanMessage(content="Soy un inversor moderado")],
    }
    result2 = graph.invoke(state2, config=config)
    # Ahora sí debe generar recomendación
    assert result2.get("recommendation") is not None
    assert result2["recommendation"]["ticker"] == "AAPL"
    # Y estar almacenada en el store
    stored_recs = list(store.search(("user", "usr-test-4", "recommendations")))
    assert len(stored_recs) >= 1
