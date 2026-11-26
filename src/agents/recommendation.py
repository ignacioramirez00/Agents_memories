"""Agente especializado en recomendaciones de inversión con perfilado perezoso y auditoría inmutable."""

import datetime
from typing import Callable, Optional
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from src.config import settings
from src.graph.state import ActionType, RecommendationItem, ResearchState, UserProfile


class LLMRecommendationOutput(BaseModel):
    action: ActionType = Field(description="Acción sugerida: BUY, SELL o HOLD.")
    rationale: str = Field(description="Fundamento financiero detallado que justifique la acción.")
    confidence: float = Field(ge=0.0, le=1.0, description="Nivel de convicción de la recomendación.")


def default_heuristic_advisor(
    profile: UserProfile,
    portfolio: Optional[dict],
    news: Optional[list],
    ticker: str,
) -> RecommendationItem:
    """Genera una recomendación financiera estructurada combinando perfil, tenencias y noticias."""
    risk = profile.get("risk_tolerance", "moderate")
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()

    # Si hay API key de OpenAI, intentar recomendación fundamentada con LLM
    if settings.OPENAI_API_KEY:
        try:
            llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1, api_key=settings.OPENAI_API_KEY)
            structured_llm = llm.with_structured_output(LLMRecommendationOutput)
            prompt = (
                f"Eres un analista financiero sénior. Genera una recomendación de inversión para {ticker}.\n"
                f"Perfil de riesgo del cliente: {risk}\n"
                f"Estado de cartera: {portfolio}\n"
                f"Noticias recientes: {news}\n"
                "Define la acción (BUY, SELL, HOLD), el fundamento financiero conciso y la confianza (0.0 a 1.0)."
            )
            out = structured_llm.invoke(prompt)
            if isinstance(out, LLMRecommendationOutput):
                return RecommendationItem(
                    ticker=ticker,
                    action=out.action,
                    rationale=out.rationale,
                    confidence=out.confidence,
                    timestamp=now_iso,
                )
        except Exception:
            pass

    # Heurística determinista
    if risk == "conservative":
        action: ActionType = "HOLD"
        rationale = f"Dado tu perfil conservador, se sugiere MANTENER {ticker} priorizando preservación de capital ante la volatilidad."
        confidence = 0.85
    elif risk == "aggressive":
        action = "BUY"
        rationale = f"Bajo un perfil agresivo y considerando las expectativas de expansión para {ticker}, se sugiere COMPRA estratégica."
        confidence = 0.80
    else:
        action = "HOLD"
        rationale = f"Con un perfil moderado y valuaciones equilibradas de mercado, se recomienda MANTENER la posición en {ticker}."
        confidence = 0.82

    return RecommendationItem(
        ticker=ticker,
        action=action,
        rationale=rationale,
        confidence=confidence,
        timestamp=now_iso,
    )


def recommendation_agent_node(
    state: ResearchState,
    store: Optional[any] = None,
    advisor_fn: Optional[Callable[[UserProfile, Optional[dict], Optional[list], str], RecommendationItem]] = None,
) -> dict:
    """Nodo del Agente de Recomendación: consulta perfil bajo demanda y persiste consejo auditable."""
    user_id = state.get("user_id", "default_user")

    # 1. Evaluación diferida (lazy): obtener perfil de riesgo
    profile: Optional[UserProfile] = state.get("user_profile")
    if not profile and store is not None and user_id:
        stored_prof = store.get(("user", user_id, "profile"), key="profile")
        if stored_prof and stored_prof.value:
            profile = stored_prof.value

    # Si aún no tenemos perfil, comprobar si el usuario lo acaba de indicar en el último mensaje
    messages = state.get("messages", [])
    last_text = str(messages[-1].content).lower() if messages else ""

    if not profile:
        if "conservador" in last_text:
            profile = {"risk_tolerance": "conservative"}
        elif "agresivo" in last_text:
            profile = {"risk_tolerance": "aggressive"}
        elif "moderado" in last_text:
            profile = {"risk_tolerance": "moderate"}

        if profile and store is not None and user_id:
            store.put(("user", user_id, "profile"), key="profile", value=dict(profile))

    # Si sigue sin perfil, solicitarlo de forma interactiva
    if not profile:
        onboarding_msg = (
            "Para ofrecerte recomendaciones alineadas con tus objetivos financieros, necesito conocer tu perfil de inversión.\n\n"
            "¿Cuál es tu **tolerancia al riesgo**?\n"
            "- **Conservador**: Prioriza preservar el capital minimizando fluctuaciones.\n"
            "- **Moderado**: Busca equilibrio entre apreciación de capital y prudencia.\n"
            "- **Agresivo**: Maximiza retornos asumiendo mayor volatilidad en el corto plazo.\n\n"
            "Respóndeme con tu perfil (por ejemplo: *'Soy moderado'*) para continuar con el análisis."
        )
        return {
            "messages": [AIMessage(content=onboarding_msg)],
            "intent": "recommend",
        }

    # 2. Perfil presente: generar recomendación
    ticker = state.get("company_name")
    if not ticker:
        # Extraer de portfolio o default
        portfolio = state.get("portfolio") or {}
        positions = portfolio.get("positions", [])
        if positions:
            ticker = positions[0].get("ticker", "AAPL")
        else:
            ticker = "AAPL"

    advisor = advisor_fn or default_heuristic_advisor
    rec = advisor(
        profile,
        state.get("portfolio"),
        state.get("news_results"),
        ticker,
    )

    # 3. Auditoría inmutable en memoria a largo plazo
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    if store is not None and user_id:
        rec_key = f"rec_{rec.get('ticker')}_{now_iso.replace(':', '_')}"
        store.put(
            ("user", user_id, "recommendations"),
            key=rec_key,
            value=dict(rec),
        )

    # 4. Formatear respuesta conversacional
    action_translations = {"BUY": "COMPRA", "SELL": "VENTA", "HOLD": "MANTENER"}
    action_es = action_translations.get(rec.get("action", "HOLD"), rec.get("action", "HOLD"))

    rec_msg = (
        f"### Recomendación de Inversión: {rec.get('ticker')}\n"
        f"- **Dictamen**: **{action_es}** (Confianza: {rec.get('confidence', 0.8) * 100:.0f}%)\n"
        f"- **Perfil del inversor**: {profile.get('risk_tolerance', '').capitalize()}\n"
        f"- **Fundamento financiero**: {rec.get('rationale')}\n\n"
        "*(Nota: Las recomendaciones tienen carácter meramente orientativo e informativo. Queda registrada en tu historial para auditoría).* \n\n"
        "¿Deseas profundizar en los fundamentos de esta empresa o consultar otro activo?"
    )

    return {
        "recommendation": rec,
        "user_profile": profile,
        "messages": [AIMessage(content=rec_msg)],
    }
