"""Unit tests for Portfolio Agent consolidation, connectors, and fallback resilience."""
import pytest
from langgraph.store.memory import InMemoryStore
from langchain_core.messages import HumanMessage
from src.graph.state import ResearchState, PortfolioSnapshot
from src.tools.portfolio import (
    fetch_custom_api_positions,
    fetch_iol_positions,
    consolidate_positions,
)
from src.agents.portfolio import portfolio_agent_node


def test_custom_api_connector():
    """Valida el extractor de la API personalizada autenticada con Bearer token."""
    mock_response = [
        {"ticker": "AAPL", "quantity": 10.0, "current_price": 230.0},
        {"ticker": "NVDA", "quantity": 5.0, "current_price": 140.0},
    ]

    class MockClient:
        def get(self, url, headers=None, timeout=None):
            class Response:
                status_code = 200
                def json(self):
                    return mock_response
            return Response()

    positions = fetch_custom_api_positions(
        api_url="https://api.myinvestments.com",
        token="test-token-123",
        client=MockClient(),
    )

    assert len(positions) == 2
    assert positions[0]["ticker"] == "AAPL"
    assert positions[0]["market_value"] == 2300.0
    assert positions[0]["source"] == "custom_api"


def test_portfolio_agent_live_consolidation():
    """Valida consolidación en vivo y persistencia en store."""
    store = InMemoryStore()
    user_id = "user-portfolio-1"

    def mock_fetcher():
        return [
            {"ticker": "AAPL", "quantity": 10.0, "current_price": 200.0, "market_value": 2000.0, "source": "custom_api"},
            {"ticker": "GGAL.BA", "quantity": 100.0, "current_price": 50.0, "market_value": 5000.0, "source": "iol"},
        ]

    state: ResearchState = {
        "user_id": user_id,
        "messages": [HumanMessage(content="¿Cuál es el estado de mi portafolio?")],
    }

    result = portfolio_agent_node(state, store=store, sources_fetcher=mock_fetcher)

    assert "portfolio" in result
    portfolio = result["portfolio"]
    assert portfolio["is_fallback"] is False
    assert portfolio["total_value"] == 7000.0
    assert len(portfolio["positions"]) == 2

    # Verifica persistencia en store
    stored = store.get(("user", user_id, "portfolio"), key="latest")
    assert stored is not None
    assert stored.value["total_value"] == 7000.0


def test_portfolio_agent_network_failure_fallback():
    """Valida que ante un error de red se recupere la instantánea anterior con advertencia de fallback."""
    store = InMemoryStore()
    user_id = "user-portfolio-fallback"

    # Pre-cargar una instantánea histórica en el store
    cached_snapshot: PortfolioSnapshot = {
        "positions": [
            {"ticker": "YPFD.BA", "quantity": 50.0, "current_price": 30.0, "market_value": 1500.0, "source": "iol"}
        ],
        "total_value": 1500.0,
        "updated_at": "2026-11-20T10:00:00Z",
        "is_fallback": False,
    }
    store.put(("user", user_id, "portfolio"), key="latest", value=cached_snapshot)

    # Simular caída de red en las APIs externas
    def failing_fetcher():
        raise TimeoutError("Conexión agotada al contactar IOL y API personalizada")

    state: ResearchState = {
        "user_id": user_id,
        "messages": [HumanMessage(content="Ver mi cartera")],
    }

    result = portfolio_agent_node(state, store=store, sources_fetcher=failing_fetcher)

    assert "portfolio" in result
    portfolio = result["portfolio"]
    assert portfolio["is_fallback"] is True
    assert portfolio["total_value"] == 1500.0
    assert len(portfolio["positions"]) == 1

    # Debe incluir una advertencia explícita en los mensajes
    msg_content = result["messages"][0].content
    assert "advertencia" in msg_content.lower() or "respaldo" in msg_content.lower()
    assert "2026-11-20" in msg_content
