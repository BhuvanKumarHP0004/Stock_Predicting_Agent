import os
from typing import Dict, Any
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from agents.state import AgentState

# Define Pydantic models for structured output
class TechnicalAnalysis(BaseModel):
    trend: str = Field(description="The current price trend: 'bullish', 'bearish', or 'neutral'")
    rsi: int = Field(description="Estimated RSI (0-100) based on market data")
    support: float = Field(description="Estimated support price level")
    resistance: float = Field(description="Estimated resistance price level")
    analysis_summary: str = Field(description="Brief reasoning for the technical analysis")

class FundamentalAnalysis(BaseModel):
    pe_ratio_assessment: str = Field(description="Assessment of the PE ratio (e.g., undervalued, overvalued)")
    financial_health: str = Field(description="Overall financial health score out of 100")
    growth_prospects: str = Field(description="Future growth prospects based on fundamentals")
    analysis_summary: str = Field(description="Brief reasoning for the fundamental analysis")

class SentimentAnalysis(BaseModel):
    overall_sentiment: str = Field(description="The general sentiment: 'positive', 'negative', or 'neutral'")
    sentiment_score: float = Field(description="Sentiment score from 0.0 (very negative) to 1.0 (very positive)")
    key_drivers: str = Field(description="The main news drivers for this sentiment")

def get_llm():
    # Helper to get the LLM if API key is set, else None
    if not os.environ.get("GEMINI_API_KEY"):
        return None
    return ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.environ.get("GEMINI_API_KEY"))

def technical_analyst(state: AgentState) -> Dict[str, Any]:
    print("[Analyst Agent] Running Technical Analysis...")
    llm = get_llm()
    market_data = state.get("market_data", {})
    
    if not llm:
        return {"technical_analysis": {"trend": "neutral", "rsi": 50, "support": 0, "resistance": 0, "analysis_summary": "Mocked (No API Key)"}}
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert technical analyst. Given the market data for a stock, provide a technical analysis."),
        ("user", "Market Data: {data}")
    ])
    chain = prompt | llm.with_structured_output(TechnicalAnalysis)
    result = chain.invoke({"data": str(market_data)})
    return {"technical_analysis": result.dict()}

def fundamental_analyst(state: AgentState) -> Dict[str, Any]:
    print("[Analyst Agent] Running Fundamental Analysis...")
    llm = get_llm()
    fund_data = state.get("fundamental_data", {})
    
    if not llm:
        return {"fundamental_analysis": {"pe_ratio_assessment": "neutral", "financial_health": "50", "growth_prospects": "unknown", "analysis_summary": "Mocked (No API Key)"}}
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert fundamental analyst. Given the fundamental data for a stock, provide a fundamental analysis."),
        ("user", "Fundamental Data: {data}")
    ])
    chain = prompt | llm.with_structured_output(FundamentalAnalysis)
    result = chain.invoke({"data": str(fund_data)})
    return {"fundamental_analysis": result.dict()}

def sentiment_analyst(state: AgentState) -> Dict[str, Any]:
    print("[Analyst Agent] Running Sentiment Analysis...")
    llm = get_llm()
    news = state.get("news_data", [])
    
    if not llm:
        return {"sentiment_analysis": {"overall_sentiment": "neutral", "sentiment_score": 0.5, "key_drivers": "Mocked (No API Key)"}}
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert sentiment analyst. Given the latest news headlines for a stock, analyze the market sentiment."),
        ("user", "News: {data}")
    ])
    chain = prompt | llm.with_structured_output(SentimentAnalysis)
    result = chain.invoke({"data": str(news)})
    return {"sentiment_analysis": result.dict()}

def analyst_node(state: AgentState) -> Dict[str, Any]:
    tech = technical_analyst(state)
    fund = fundamental_analyst(state)
    sent = sentiment_analyst(state)
    
    state["messages"].append("Analysts completed evaluation using LLM.")
    
    return {
        "technical_analysis": tech["technical_analysis"],
        "fundamental_analysis": fund["fundamental_analysis"],
        "sentiment_analysis": sent["sentiment_analysis"],
        "messages": state["messages"]
    }
