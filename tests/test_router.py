"""Unit tests for Intent Router and Clarification Node."""
import pytest
from langchain_core.messages import HumanMessage, AIMessage
from src.graph.state import ResearchState
from src.graph.router import (
    RouterOutput,
    classify_intent,
    router_node,
    route_intent,
    clarification_node,
)


def test_route_intent_high_confidence():
    """Valida que consultas con confianza >= 0.70 enruten a sus respectivos agentes."""
    state_news: ResearchState = {"intent": "news", "confidence": 0.85}
    assert route_intent(state_news) == "news_agent"

    state_portfolio: ResearchState = {"intent": "portfolio", "confidence": 0.90}
    assert route_intent(state_portfolio) == "portfolio_agent"

    state_rec: ResearchState = {"intent": "recommend", "confidence": 0.75}
    assert route_intent(state_rec) == "recommendation_agent"

    state_gen: ResearchState = {"intent": "general", "confidence": 0.80}
    assert route_intent(state_gen) == "assistant"

    state_bye: ResearchState = {"intent": "goodbye", "confidence": 0.95}
    assert route_intent(state_bye) == "assistant"


def test_route_intent_low_confidence():
    """Valida que consultas con confianza < 0.70 redirijan a clarification_node."""
    state_ambiguous: ResearchState = {
        "intent": "recommend",
        "confidence": 0.55,
        "suggested_intents": ["recommend", "portfolio"],
    }
    assert route_intent(state_ambiguous) == "clarification_node"


def test_clarification_node():
    """Valida que clarification_node formule las 2 opciones candidatas y marque intent clarify."""
    state: ResearchState = {
        "messages": [HumanMessage(content="¿Qué pasa con Apple?")],
        "confidence": 0.50,
        "suggested_intents": ["news", "portfolio"],
    }

    result = clarification_node(state)

    assert result["intent"] == "clarify"
    assert "messages" in result
    assert len(result["messages"]) == 1
    last_msg = result["messages"][0]
    assert isinstance(last_msg, AIMessage)
    # Debe mencionar las opciones
    assert "noticias" in last_msg.content.lower() or "news" in last_msg.content.lower()
    assert "cartera" in last_msg.content.lower() or "portafolio" in last_msg.content.lower() or "portfolio" in last_msg.content.lower()


def test_router_node_with_structured_mock():
    """Valida que router_node actualice ResearchState con intent, confidence y suggested_intents."""
    mock_output = RouterOutput(
        intent="news",
        confidence=0.92,
        suggested_intents=["news", "general"],
    )

    state: ResearchState = {
        "messages": [HumanMessage(content="Cuáles son las últimas noticias de YPF?")],
    }

    result = router_node(state, classifier=lambda _: mock_output)

    assert result["intent"] == "news"
    assert result["confidence"] == 0.92
    assert result["suggested_intents"] == ["news", "general"]

