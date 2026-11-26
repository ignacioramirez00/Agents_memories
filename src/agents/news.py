"""Agente especializado en recopilación de noticias e inteligencia financiera."""

import datetime
from typing import Callable, List, Optional
from langchain_core.messages import AIMessage
from src.graph.state import NewsItem, ResearchState
from src.tools.news import classify_asset, search_news


def extract_query_or_ticker(state: ResearchState) -> str:
    """Extrae el ticker o tema principal a partir de los mensajes o del estado."""
    if state.get("company_name"):
        return state["company_name"]

    messages = state.get("messages", [])
    if not messages:
        return "AAPL"

    content = str(messages[-1].content)
    # Buscar patrones de tickers como AAPL, GGAL.BA, YPFD, etc.
    import re
    tokens = re.findall(r"\b[A-Za-z]{2,6}(?:\.BA)?\b", content)
    for tok in tokens:
        upper_tok = tok.upper()
        if upper_tok not in {"NOTICIAS", "NOTICIA", "HOLA", "QUE", "CUALES", "INFO", "APPLE", "MERCADO", "VER"}:
            return upper_tok

    if "apple" in content.lower():
        return "AAPL"
    if "ypf" in content.lower():
        return "YPFD"
    if "galicia" in content.lower():
        return "GGAL"

    return "AAPL"


def news_agent_node(
    state: ResearchState,
    store: Optional[any] = None,
    fetcher: Optional[Callable[[str], List[NewsItem]]] = None,
) -> dict:
    """Nodo del Agente de Noticias: busca información relevante, actualiza estado y almacena historial."""
    ticker_query = extract_query_or_ticker(state)
    asset_info = classify_asset(ticker_query)
    ticker = asset_info["clean_ticker"]

    news_items = search_news(ticker, fetcher=fetcher)

    # Persistencia en memoria a largo plazo si store y user_id están presentes
    user_id = state.get("user_id")
    if store is not None and user_id:
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        key = f"news_{ticker}_{timestamp.replace(':', '_')}"
        store.put(
            ("user", user_id, "news_history"),
            key=key,
            value={
                "ticker": ticker,
                "asset_info": asset_info,
                "articles": news_items,
                "recorded_at": timestamp,
            },
        )

    # Construir síntesis conversacional
    headlines = "\n".join([f"- **{n.get('title')}** ({n.get('source')}): {n.get('summary')}" for n in news_items])
    market_str = "Mercado Argentino (BCBA)" if asset_info["is_argentine"] else "Mercado Internacional (EE.UU.)"

    response_text = (
        f"### Inteligencia de Mercado: {ticker}\n"
        f"**Mercado detectado**: {market_str}\n\n"
        f"Últimas novedades recopiladas:\n{headlines}\n\n"
        "¿Deseas analizar el impacto de estas noticias en tu portafolio o recibir una recomendación de inversión?"
    )

    return {
        "news_results": news_items,
        "company_name": ticker,
        "messages": [AIMessage(content=response_text)],
    }
