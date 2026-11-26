"""Definición del estado compartido para el asistente de investigación financiera."""

from typing import Annotated, Any, Dict, List, Literal, Optional
from typing_extensions import TypedDict
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

IntentType = Literal["news", "portfolio", "recommend", "clarify", "general", "goodbye"]
ActionType = Literal["BUY", "SELL", "HOLD"]


class PositionItem(TypedDict, total=False):
    ticker: str
    quantity: float
    current_price: float
    market_value: float
    source: str  # "custom_api" | "iol"


class PortfolioSnapshot(TypedDict, total=False):
    positions: List[PositionItem]
    total_value: float
    updated_at: str
    is_fallback: bool


class NewsItem(TypedDict, total=False):
    title: str
    summary: str
    source: str
    url: Optional[str]
    published_at: Optional[str]


class RecommendationItem(TypedDict, total=False):
    ticker: str
    action: ActionType
    rationale: str
    confidence: float
    timestamp: str


class UserProfile(TypedDict, total=False):
    risk_tolerance: Literal["conservative", "moderate", "aggressive"]
    preferences: Optional[Dict[str, Any]]


class ResearchState(TypedDict, total=False):
    """Estado compartido durante una investigación financiera y seguimiento de cartera."""

    messages: Annotated[List[AnyMessage], add_messages]
    user_id: str
    last_interaction_at: Optional[str]
    intent: Optional[IntentType]
    confidence: Optional[float]
    suggested_intents: Optional[List[str]]
    portfolio: Optional[PortfolioSnapshot]
    user_profile: Optional[UserProfile]
    news_results: Optional[List[NewsItem]]
    recommendation: Optional[RecommendationItem]

    # Campos legacy para compatibilidad
    company_name: Optional[str]
    financial_data: Optional[Dict[str, Any]]
    investment_thesis: Optional[Dict[str, Any]]
    macro_context: Optional[Dict[str, Any]]
