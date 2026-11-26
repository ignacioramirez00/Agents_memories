"""Enrutador estructurado de intenciones y nodo de aclaración."""

from typing import Callable, List, Literal, Optional
from pydantic import BaseModel, Field
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from src.config import settings
from src.graph.state import IntentType, ResearchState

ROUTER_INTENTS = Literal["news", "portfolio", "recommend", "general", "goodbye"]

INTENT_DESCRIPTIONS = {
    "news": "Consultar noticias e información de mercado",
    "portfolio": "Revisar la cartera de inversiones y posiciones actuales",
    "recommend": "Obtener recomendaciones de compra, venta o mantenimiento",
    "general": "Hacer una pregunta o conversación general sobre finanzas",
    "goodbye": "Despedirse o finalizar la sesión",
}


class RouterOutput(BaseModel):
    """Esquema de salida estructurada del clasificador de intenciones."""

    intent: ROUTER_INTENTS = Field(
        description="Intención principal identificada en la consulta del usuario."
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Puntaje de confianza de la clasificación (0.0 a 1.0).",
    )
    suggested_intents: List[str] = Field(
        default_factory=list,
        description="Las dos interpretaciones más probables cuando la confianza es menor al 70%.",
    )


def default_rule_classifier(query: str) -> RouterOutput:
    """Clasificador heurístico de respaldo cuando no se usa API externa o en modo local."""
    q = query.lower().strip()

    if any(w in q for w in ["chau", "adios", "adiós", "salir", "cerrar", "hasta luego"]):
        return RouterOutput(intent="goodbye", confidence=0.95, suggested_intents=["goodbye", "general"])

    if any(w in q for w in ["noticia", "noticias", "novedad", "diario", "reporte", "news"]):
        return RouterOutput(intent="news", confidence=0.88, suggested_intents=["news", "recommend"])

    if any(w in q for w in ["cartera", "portafolio", "posicion", "posiciones", "tenencias", "activos", "cuánto tengo"]):
        return RouterOutput(intent="portfolio", confidence=0.89, suggested_intents=["portfolio", "recommend"])

    if any(w in q for w in ["recomienda", "recomendame", "recomendación", "compro", "vendo", "mantengo", "qué hago con", "que hago con"]):
        # Si la pregunta es "¿qué hago con...?", suele ser ambigua entre noticias, cartera o recomendación
        if "que hago con" in q or "qué hago con" in q:
            return RouterOutput(
                intent="recommend",
                confidence=0.55,
                suggested_intents=["news", "portfolio"],
            )
        return RouterOutput(intent="recommend", confidence=0.82, suggested_intents=["recommend", "portfolio"])

    return RouterOutput(intent="general", confidence=0.80, suggested_intents=["general", "news"])


def classify_intent(query: str, model: Optional[ChatOpenAI] = None) -> RouterOutput:
    """Clasifica la intención del usuario usando ChatOpenAI estructurado o heurística."""
    if not settings.OPENAI_API_KEY:
        return default_rule_classifier(query)

    try:
        llm = model or ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.0,
            api_key=settings.OPENAI_API_KEY,
        )
        structured_llm = llm.with_structured_output(RouterOutput)
        prompt = (
            "Eres un enrutador financiero de alta precisión. Clasifica la intención del usuario en una de: "
            "news, portfolio, recommend, general, goodbye. "
            "Asigna una confianza de 0.0 a 1.0. Si la intención no es 100% obvia o puede interpretarse "
            "de múltiples formas, asigna una confianza menor a 0.70 y lista las 2 opciones principales en suggested_intents.\n\n"
            f"Consulta: {query}"
        )
        result = structured_llm.invoke(prompt)
        if isinstance(result, RouterOutput):
            return result
        return default_rule_classifier(query)
    except Exception:
        return default_rule_classifier(query)


def router_node(
    state: ResearchState,
    classifier: Optional[Callable[[str], RouterOutput]] = None,
) -> dict:
    """Nodo del grafo que analiza el último mensaje y actualiza intención y confianza."""
    messages = state.get("messages", [])
    query = messages[-1].content if messages else ""

    classify_fn = classifier or classify_intent
    output = classify_fn(str(query))

    return {
        "intent": output.intent,
        "confidence": output.confidence,
        "suggested_intents": output.suggested_intents,
    }


def route_intent(state: ResearchState) -> str:
    """Función de arista condicional para enrutar según intención y umbral de confianza."""
    confidence = state.get("confidence", 1.0)
    if confidence < 0.70:
        return "clarification_node"

    intent = state.get("intent", "general")
    if intent == "news":
        return "news_agent"
    if intent == "portfolio":
        return "portfolio_agent"
    if intent == "recommend":
        return "recommendation_agent"

    return "assistant"


def clarification_node(state: ResearchState) -> dict:
    """Nodo que solicita confirmación al usuario ante consultas ambiguas (< 70% de confianza)."""
    suggested = state.get("suggested_intents") or ["news", "portfolio"]
    opt_labels = [INTENT_DESCRIPTIONS.get(opt, opt) for opt in suggested[:2]]

    text = (
        "No estoy seguro de qué necesitas con exactitud. ¿Te refieres a alguna de estas opciones?\n"
        f"1. {opt_labels[0]}\n"
        f"2. {opt_labels[1]}\n\n"
        "Por favor, aclárame tu intención para poder ayudarte mejor."
    )

    return {
        "intent": "clarify",
        "messages": [AIMessage(content=text)],
    }

