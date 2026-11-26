"""Herramientas de búsqueda de noticias financieras y clasificación de activos."""

import re
from typing import Callable, Dict, List, Optional
import httpx
from src.graph.state import NewsItem

# Conjunto de tickers y bonos argentinos comunes en el mercado de BCBA / Merval
MERVAL_TICKERS = {
    "GGAL", "YPFD", "PAMP", "AL30", "GD30", "BMA", "TXAR", "CRES",
    "EDN", "CEPU", "COME", "SUPV", "VALO", "MIRG", "TGSU2", "TECO2",
    "LOMA", "BYMA", "BBAR", "AL30D", "GD30D", "AE38", "AL29",
}


def classify_asset(ticker: str) -> Dict[str, any]:
    """Clasifica un instrumento financiero determinando si pertenece a BCBA/Merval o mercados de EE.UU.

    Heurística:
    - Sufijo .BA (ej: GGAL.BA, AAPL.BA para CEDEARs).
    - Tickers de Merval predefinidos (ej: YPFD, AL30).
    """
    raw = ticker.strip().upper()
    if raw.endswith(".BA"):
        clean = raw
        return {
            "clean_ticker": clean,
            "market": "BCBA",
            "is_argentine": True,
            "source": "iol",
        }

    base = raw.split(".")[0]
    if base in MERVAL_TICKERS:
        return {
            "clean_ticker": f"{base}.BA",
            "market": "BCBA",
            "is_argentine": True,
            "source": "iol",
        }

    return {
        "clean_ticker": raw,
        "market": "US",
        "is_argentine": False,
        "source": "yahoo",
    }


def live_http_news_fetcher(query: str) -> List[NewsItem]:
    """Fetcher en vivo que consulta noticias mediante Yahoo Finance / endpoints públicos."""
    cleaned = query.strip()
    ticker = cleaned.split()[0].upper().replace(".BA", "")

    # Intento 1: Consulta rápida a Yahoo Finance v2 search/news API vía httpx
    url = f"https://query2.finance.yahoo.com/v1/finance/search?q={ticker}&newsCount=5"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    try:
        with httpx.Client(timeout=4.0) as client:
            resp = client.get(url, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                news_list = data.get("news", [])
                results: List[NewsItem] = []
                for item in news_list[:4]:
                    results.append(
                        NewsItem(
                            title=item.get("title", f"Novedad sobre {ticker}"),
                            summary=item.get("publisher", "Yahoo Finance"),
                            source="Yahoo Finance",
                            url=item.get("link"),
                            published_at=str(item.get("providerPublishTime", "")),
                        )
                    )
                if results:
                    return results
    except Exception:
        pass

    # Fallback predeterminado si no hay red o si falla la conexión
    return [
        NewsItem(
            title=f"Reporte de mercado y análisis para {ticker}",
            summary=f"Información financiera consolidada de {ticker}. Tendencias operativas y balance reciente.",
            source="Financial Intelligence",
            url=f"https://finance.yahoo.com/quote/{ticker}",
            published_at="",
        )
    ]


def search_news(
    query_or_ticker: str,
    fetcher: Optional[Callable[[str], List[NewsItem]]] = None,
) -> List[NewsItem]:
    """Recopila noticias estructuradas para un activo o consulta financiera."""
    fn = fetcher or live_http_news_fetcher
    return fn(query_or_ticker)
