"""Conectores para la API personalizada con Bearer token e Invertir Online (IOL)."""

import os
from typing import Any, Dict, List, Optional
import httpx
from src.graph.state import PositionItem


def fetch_custom_api_positions(
    api_url: str,
    token: str,
    client: Optional[Any] = None,
) -> List[PositionItem]:
    """Consulta las posiciones del usuario en la API personalizada autenticada con Bearer token."""
    url = f"{api_url.rstrip('/')}/positions"
    headers = {"Authorization": f"Bearer {token}"}

    if client is not None:
        resp = client.get(url, headers=headers, timeout=5.0)
    else:
        with httpx.Client(timeout=5.0) as default_client:
            resp = default_client.get(url, headers=headers)

    if resp.status_code != 200:
        raise RuntimeError(f"Error {resp.status_code} al consultar API personalizada.")

    raw_items = resp.json()
    positions: List[PositionItem] = []
    for item in raw_items:
        qty = float(item.get("quantity", 0.0))
        price = float(item.get("current_price", 0.0))
        positions.append(
            PositionItem(
                ticker=str(item.get("ticker", "")).upper(),
                quantity=qty,
                current_price=price,
                market_value=float(item.get("market_value", qty * price)),
                source="custom_api",
            )
        )
    return positions


def fetch_iol_positions(
    username: str,
    password: str,
    client: Optional[Any] = None,
) -> List[PositionItem]:
    """Consulta activos y tenencias en la cuenta de Invertir Online (IOL)."""
    # En entorno real o pruebas simuladas:
    # 1. Obtener Bearer token contra https://api.invertironline.com/token (grant_type=password)
    # 2. Consultar https://api.invertironline.com/api/v2/portafolio/argentina
    token_url = "https://api.invertironline.com/token"
    portfolio_url = "https://api.invertironline.com/api/v2/portafolio/argentina"

    data = {
        "username": username,
        "password": password,
        "grant_type": "password",
    }

    if client is not None:
        token_resp = client.post(token_url, data=data, timeout=5.0)
        token = token_resp.json().get("access_token", "dummy")
        resp = client.get(
            portfolio_url,
            headers={"Authorization": f"Bearer {token}"},
            timeout=5.0,
        )
    else:
        with httpx.Client(timeout=5.0) as default_client:
            token_resp = default_client.post(token_url, data=data)
            token = token_resp.json().get("access_token", "")
            resp = default_client.get(
                portfolio_url,
                headers={"Authorization": f"Bearer {token}"},
            )

    if resp.status_code != 200:
        raise RuntimeError(f"Error {resp.status_code} al consultar cartera en IOL.")

    raw_data = resp.json()
    activos = raw_data.get("activos", [])
    positions: List[PositionItem] = []
    for a in activos:
        ticker = str(a.get("titulo", {}).get("simbolo", "")).upper()
        qty = float(a.get("cantidad", 0.0))
        price = float(a.get("ultimoPrecio", 0.0))
        positions.append(
            PositionItem(
                ticker=f"{ticker}.BA" if not ticker.endswith(".BA") else ticker,
                quantity=qty,
                current_price=price,
                market_value=float(a.get("valorizado", qty * price)),
                source="iol",
            )
        )
    return positions


def consolidate_positions() -> List[PositionItem]:
    """Heurística de consolidación que consulta las fuentes disponibles en el entorno."""
    positions: List[PositionItem] = []

    custom_url = os.getenv("CUSTOM_PORTFOLIO_API_URL")
    custom_token = os.getenv("CUSTOM_PORTFOLIO_API_TOKEN")
    if custom_url and custom_token:
        positions.extend(fetch_custom_api_positions(custom_url, custom_token))

    iol_user = os.getenv("IOL_USERNAME")
    iol_pass = os.getenv("IOL_PASSWORD")
    if iol_user and iol_pass:
        positions.extend(fetch_iol_positions(iol_user, iol_pass))

    # Fallback si no hay APIs configuradas en el entorno local
    if not positions:
        positions = [
            PositionItem(ticker="AAPL", quantity=15.0, current_price=225.0, market_value=3375.0, source="custom_api"),
            PositionItem(ticker="GGAL.BA", quantity=300.0, current_price=45.0, market_value=13500.0, source="iol"),
        ]

    return positions
