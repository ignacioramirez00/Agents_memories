"""Unit tests for Recommendation Agent, lazy profile inquiry, and audit storage."""
import pytest
from langgraph.store.memory import InMemoryStore
from langchain_core.messages import HumanMessage
from src.graph.state import ResearchState, UserProfile, RecommendationItem
from src.agents.recommendation import recommendation_agent_node


def test_recommendation_lazy_profile_inquiry():
    """Valida que si no existe perfil de riesgo se consulte al usuario de forma diferida (lazy)."""
    store = InMemoryStore()
    user_id = "user-new-001"

    state: ResearchState = {
        "user_id": user_id,
        "messages": [HumanMessage(content="¿Me recomiendas comprar Apple?")],
    }

    result = recommendation_agent_node(state, store=store)

    # No debe generar recomendación todavía
    assert "recommendation" not in result or result["recommendation"] is None
    assert "messages" in result
    msg_content = result["messages"][0].content
    # Debe solicitar el perfil de riesgo
    assert "tolerancia al riesgo" in msg_content.lower() or "perfil" in msg_content.lower()
    assert "conservador" in msg_content.lower()
    assert "agresivo" in msg_content.lower()


def test_recommendation_generation_with_profile_and_immutable_audit():
    """Valida generación de recomendación estructurada cuando el perfil existe y su auditoría inmutable."""
    store = InMemoryStore()
    user_id = "user-existing-002"

    # Pre-guardar perfil de riesgo en el store
    profile: UserProfile = {"risk_tolerance": "moderate"}
    store.put(("user", user_id, "profile"), key="profile", value=profile)

    state: ResearchState = {
        "user_id": user_id,
        "company_name": "AAPL",
        "portfolio": {
            "positions": [
                {"ticker": "AAPL", "quantity": 10.0, "current_price": 230.0, "market_value": 2300.0, "source": "custom_api"}
            ],
            "total_value": 2300.0,
            "updated_at": "2026-11-23T00:00:00Z",
            "is_fallback": False,
        },
        "news_results": [
            {
                "title": "Resultados sólidos de Apple en el último trimestre",
                "summary": "Crecimiento del 12% en servicios e ingresos operativos.",
                "source": "Yahoo Finance",
            }
        ],
        "messages": [HumanMessage(content="¿Qué hago con mi posición en Apple?")],
    }

    def dummy_advisor(profile, portfolio, news, ticker):
        return RecommendationItem(
            ticker=ticker,
            action="HOLD",
            rationale="Dada tu tolerancia moderada y el peso actual de AAPL en cartera, se recomienda MANTENER tras los buenos resultados.",
            confidence=0.88,
            timestamp="2026-11-23T02:00:00Z",
        )

    result = recommendation_agent_node(state, store=store, advisor_fn=dummy_advisor)

    assert "recommendation" in result
    rec = result["recommendation"]
    assert rec["ticker"] == "AAPL"
    assert rec["action"] == "HOLD"
    assert rec["confidence"] == 0.88
    assert "MANTENER" in result["messages"][0].content

    # Auditoría inmutable en store bajo namespace ("user", user_id, "recommendations")
    recs_in_store = list(store.search(("user", user_id, "recommendations")))
    assert len(recs_in_store) == 1
    assert recs_in_store[0].value["action"] == "HOLD"
    assert recs_in_store[0].value["ticker"] == "AAPL"
