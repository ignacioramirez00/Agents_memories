"""Agente especializado en consolidación de portafolio y resiliencia de datos."""

import datetime
import logging
from typing import Callable, List, Optional
from langchain_core.messages import AIMessage
from src.graph.state import PortfolioSnapshot, PositionItem, ResearchState
from src.tools.portfolio import consolidate_positions

logger = logging.getLogger(__name__)


def portfolio_agent_node(
    state: ResearchState,
    store: Optional[any] = None,
    sources_fetcher: Optional[Callable[[], List[PositionItem]]] = None,
) -> dict:
    """Nodo del Agente de Portafolio: consolida posiciones externas con tolerancia a fallos."""
    user_id = state.get("user_id", "default_user")
    fetcher = sources_fetcher or consolidate_positions

    is_fallback = False
    warning_prefix = ""
    snapshot: Optional[PortfolioSnapshot] = None

    try:
        positions = fetcher()
        total_val = sum(p.get("market_value", 0.0) for p in positions)
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()

        snapshot = PortfolioSnapshot(
            positions=positions,
            total_value=total_val,
            updated_at=now_iso,
            is_fallback=False,
        )

        # Persistir la última instantánea exitosa en memoria a largo plazo
        if store is not None and user_id:
            store.put(("user", user_id, "portfolio"), key="latest", value=dict(snapshot))

    except Exception as exc:
        logger.warning("Fallo al consultar APIs en vivo de portafolio: %s. Activando fallback.", exc)
        is_fallback = True

        # Recuperar de memoria a largo plazo
        cached_record = None
        if store is not None and user_id:
            cached_record = store.get(("user", user_id, "portfolio"), key="latest")

        if cached_record and cached_record.value:
            cached_val = dict(cached_record.value)
            updated_time = cached_val.get("updated_at", "desconocida")
            snapshot = PortfolioSnapshot(
                positions=cached_val.get("positions", []),
                total_value=cached_val.get("total_value", 0.0),
                updated_at=updated_time,
                is_fallback=True,
            )
            warning_prefix = (
                f"⚠️ **Advertencia**: No fue posible conectar con los servicios en vivo de tu broker ({exc}). "
                f"Mostrando copia histórica de respaldo del {updated_time}.\n\n"
            )
        else:
            snapshot = PortfolioSnapshot(
                positions=[],
                total_value=0.0,
                updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                is_fallback=True,
            )
            warning_prefix = (
                f"⚠️ **Error**: No fue posible conectar con los servicios en vivo ni se encontró un respaldo previo: {exc}.\n\n"
            )

    # Generar tabla o resumen conversacional de las posiciones
    lines = []
    for p in snapshot.get("positions", []):
        lines.append(
            f"- **{p.get('ticker')}**: {p.get('quantity')} un. @ ${p.get('current_price', 0):,.2f} "
            f"(Total: ${p.get('market_value', 0):,.2f}) [{p.get('source')}]"
        )
    positions_str = "\n".join(lines) if lines else "Sin posiciones registradas."

    content = (
        f"{warning_prefix}### Resumen Consolidado de Cartera\n"
        f"**Valuación Total**: ${snapshot.get('total_value', 0):,.2f}\n"
        f"**Estado de los datos**: {'Copia de Respaldo (Fallback)' if snapshot.get('is_fallback') else 'En Vivo (Actualizado)'}\n\n"
        f"**Tenencias registradas**:\n{positions_str}\n\n"
        "¿Deseas solicitar una recomendación de inversión sobre tus tenencias o consultar noticias de algún activo?"
    )

    return {
        "portfolio": snapshot,
        "messages": [AIMessage(content=content)],
    }
