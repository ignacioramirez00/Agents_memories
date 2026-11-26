"""Unit tests for News Agent, asset classifier, and store persistence."""
import pytest
from langgraph.store.memory import InMemoryStore
from langchain_core.messages import HumanMessage
from src.graph.state import ResearchState
from src.tools.news import classify_asset, search_news
from src.agents.news import news_agent_node


def test_classify_asset():
    """Valida que la heurística diferencie instrumentos argentinos (.BA, Merval) de acciones de EE.UU."""
    # Tickers argentinos con .BA
    res_ba = classify_asset("GGAL.BA")
    assert res_ba["is_argentine"] is True
    assert res_ba["market"] == "BCBA"
    assert res_ba["source"] == "iol"

    # Tickers locales de Merval sin sufijo explícito
    res_ypf = classify_asset("YPFD")
    assert res_ypf["is_argentine"] is True
    assert res_ypf["market"] == "BCBA"

    # Ticker estadounidense estándar
    res_aapl = classify_asset("AAPL")
    assert res_aapl["is_argentine"] is False
    assert res_aapl["market"] == "US"
    assert res_aapl["source"] == "yahoo"


def test_search_news_with_custom_fetcher():
    """Valida agregación estructurada de noticias con un fetcher simulado."""
    def dummy_fetcher(query: str):
        return [
            {
                "title": f"Reporte trimestral de {query}",
                "summary": "Ganancias récord y crecimiento del 15%.",
                "source": "Yahoo Finance",
                "url": "https://example.com/news/1",
                "published_at": "2026-11-23T00:00:00Z",
            }
        ]

    items = search_news("AAPL", fetcher=dummy_fetcher)
    assert len(items) == 1
    assert items[0]["title"] == "Reporte trimestral de AAPL"
    assert items[0]["source"] == "Yahoo Finance"


def test_news_agent_node_updates_state_and_persists_store():
    """Valida que news_agent actualice news_results y guarde en el namespace de largo plazo."""
    store = InMemoryStore()
    user_id = "user-test-456"

    state: ResearchState = {
        "user_id": user_id,
        "messages": [HumanMessage(content="¿Qué noticias hay de Apple (AAPL)?")],
    }

    def dummy_fetcher(query: str):
        return [
            {
                "title": "Apple anuncia nuevos chips M5",
                "summary": "Presentación oficial con mejoras de IA.",
                "source": "DuckDuckGo",
                "url": "https://example.com/aapl-m5",
                "published_at": "2026-11-23T01:00:00Z",
            }
        ]

    result = news_agent_node(state, store=store, fetcher=dummy_fetcher)

    # 1. Actualiza estado
    assert "news_results" in result
    assert len(result["news_results"]) == 1
    assert result["news_results"][0]["title"] == "Apple anuncia nuevos chips M5"
    assert "messages" in result
    assert "Apple anuncia nuevos chips M5" in result["messages"][0].content

    # 2. Persiste en store namespace ("user", user_id, "news_history")
    items = list(store.search(("user", user_id, "news_history")))
    assert len(items) >= 1
    stored_data = items[0].value
    assert "articles" in stored_data or "title" in stored_data
