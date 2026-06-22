import os
from typing import Dict, Any
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from agents.state import AgentState

class RiskAssessment(BaseModel):
    risk_level: str = Field(description="The risk level: 'low', 'medium', or 'high'")
    max_position_size: int = Field(description="Maximum number of shares allowed to be traded based on risk")
    approved_for_trading: bool = Field(description="Whether the current setup is approved to proceed to decision making")
    reasoning: str = Field(description="Reasoning for the risk assessment")

def risk_management_node(state: AgentState) -> Dict[str, Any]:
    print("[Risk Agent] Assessing Portfolio Risk...")
    
    if not os.environ.get("GEMINI_API_KEY"):
        return {
            "risk_assessment": {
                "risk_level": "medium",
                "max_position_size": 100,
                "approved_for_trading": True,
                "reasoning": "Mocked (No API Key)"
            },
            "messages": state["messages"] + ["Risk assessment mocked."]
        }
    
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.environ.get("GEMINI_API_KEY"))
    
    # Assess technical, fundamental, and sentiment
    tech = state.get("technical_analysis", {})
    fund = state.get("fundamental_analysis", {})
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a Chief Risk Officer. Assess the trading risk based on the technical and fundamental analysis provided. Output the max position size (between 0 and 1000) and whether to approve trading."),
        ("user", "Technical Analysis: {tech}\nFundamental Analysis: {fund}")
    ])
    
    chain = prompt | llm.with_structured_output(RiskAssessment)
    result = chain.invoke({"tech": str(tech), "fund": str(fund)})
    
    state["messages"].append(f"Risk assessment completed. Level: {result.risk_level}")
    
    return {
        "risk_assessment": result.dict(),
        "messages": state["messages"]
    }
