import os
from typing import Dict, Any
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from agents.state import AgentState

class TradeDecision(BaseModel):
    action: str = Field(description="The trading action: 'BUY', 'SELL', or 'HOLD'")
    ticker: str = Field(description="The ticker symbol")
    amount: int = Field(description="Number of shares to trade (0 if HOLD)")
    confidence: float = Field(description="Confidence level in the decision (0.0 to 1.0)")
    reasoning: str = Field(description="Explanation for the decision")

def reasoning_decision_node(state: AgentState) -> Dict[str, Any]:
    print("[Decision Agent] Making Trading Decision...")
    
    ticker = state.get("market_data", {}).get("ticker", "UNKNOWN")
    
    if not os.environ.get("GEMINI_API_KEY"):
        return {
            "trade_decision": {
                "action": "HOLD",
                "ticker": ticker,
                "amount": 0,
                "confidence": 0.5,
                "reasoning": "Mocked (No API Key)"
            },
            "messages": state["messages"] + ["Decision mocked."]
        }
        
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.environ.get("GEMINI_API_KEY"))
    
    tech = state.get("technical_analysis", {})
    sent = state.get("sentiment_analysis", {})
    risk = state.get("risk_assessment", {})
    
    if not risk.get("approved_for_trading", False):
        state["messages"].append("Decision forced to HOLD due to risk limits.")
        return {
            "trade_decision": {
                "action": "HOLD", "ticker": ticker, "amount": 0, "confidence": 1.0, "reasoning": "Risk limit exceeded."
            },
            "messages": state["messages"]
        }
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are the central decision maker for an autonomous trading firm. Given the technical, sentiment, and risk analysis, decide whether to BUY, SELL, or HOLD. You must respect the max_position_size from the risk assessment."),
        ("user", "Ticker: {ticker}\nTechnical: {tech}\nSentiment: {sent}\nRisk: {risk}")
    ])
    
    chain = prompt | llm.with_structured_output(TradeDecision)
    result = chain.invoke({
        "ticker": ticker,
        "tech": str(tech),
        "sent": str(sent),
        "risk": str(risk)
    })
    
    state["messages"].append(f"Decision made: {result.action} {result.amount} shares.")
    
    return {
        "trade_decision": result.dict(),
        "messages": state["messages"]
    }
