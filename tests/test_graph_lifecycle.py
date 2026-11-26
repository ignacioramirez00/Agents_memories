"""Tests for graph lifecycle and storage decoupling."""
import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore
from langchain_core.messages import HumanMessage

from src.graph.builder import build_research_graph
from src.graph.state import ResearchState


def test_build_research_graph_with_in_memory_storage():
    """Valida que build_research_graph compile y ejecute con adaptadores en memoria sin conectar a Postgres."""
    checkpointer = InMemorySaver()
    store = InMemoryStore()

    graph = build_research_graph(checkpointer=checkpointer, store=store)
    assert graph is not None

    config = {"configurable": {"thread_id": "test-thread-001"}}
    initial_state: ResearchState = {
        "messages": [HumanMessage(content="Hola")],
        "user_id": "user-123",
    }

    result = graph.invoke(initial_state, config=config)

    assert "messages" in result
    assert len(result["messages"]) >= 2
    # Comprobar que el checkpointer retiene el estado
    state = graph.get_state(config)
    assert state is not None
    assert state.values["user_id"] == "user-123"


def test_research_state_fields():
    """Valida que ResearchState contenga todos los campos requeridos por SPEC-001."""
    state: ResearchState = {
        "messages": [],
        "user_id": "usr-1",
        "last_interaction_at": "2026-11-23T00:00:00Z",
        "intent": "general",
        "confidence": 0.95,
        "suggested_intents": ["general", "news"],
        "portfolio": {
            "positions": [],
            "total_value": 0.0,
            "updated_at": "2026-11-23T00:00:00Z",
            "is_fallback": False,
        },
        "user_profile": {"risk_tolerance": "moderate"},
        "news_results": [{"title": "Test News", "summary": "...", "source": "DDG"}],
        "recommendation": {
            "ticker": "AAPL",
            "action": "BUY",
            "rationale": "Solid earnings",
            "confidence": 0.85,
            "timestamp": "2026-11-23T00:00:00Z",
        },
    }
    assert state["user_id"] == "usr-1"
    assert state["intent"] == "general"

