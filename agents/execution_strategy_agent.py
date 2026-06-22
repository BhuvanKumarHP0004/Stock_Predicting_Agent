import os
from typing import Dict, Any
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from agents.state import AgentState

class ExecutionStrategy(BaseModel):
    order_type: str = Field(description="Type of order: 'MARKET', 'LIMIT', 'STOP'")
    algo_strategy: str = Field(description="Algorithmic execution strategy: 'TWAP', 'VWAP', 'ICEBERG', or 'DIRECT'")
    urgency: str = Field(description="Execution urgency: 'low', 'medium', or 'high'")
    target_price: float = Field(description="The target price limit (0 if MARKET order)")

def execution_strategy_node(state: AgentState) -> Dict[str, Any]:
    print("[Strategy Agent] Formulating Execution Strategy...")
    
    decision = state.get("trade_decision", {})
    current_price = state.get("market_data", {}).get("current_price", 0)
    
    if decision.get("action") == "HOLD":
        return {"execution_strategy": {}, "messages": state["messages"]}
        
    if not os.environ.get("GEMINI_API_KEY"):
        strategy = {
            "order_type": "LIMIT",
            "algo_strategy": "TWAP",
            "urgency": "medium",
            "target_price": current_price
        }
        return {"execution_strategy": strategy, "messages": state["messages"] + ["Execution strategy mocked."]}
    
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.environ.get("GEMINI_API_KEY"))
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an execution trader. Given a trade decision and current market data, decide the best execution strategy. Output the order type, algo strategy, urgency, and target price limit."),
        ("user", "Trade Decision: {decision}\nMarket Price: {price}")
    ])
    
    chain = prompt | llm.with_structured_output(ExecutionStrategy)
    result = chain.invoke({"decision": str(decision), "price": current_price})
    
    state["messages"].append(f"Execution Strategy formulated: {result.algo_strategy} at {result.order_type}")
    
    return {
        "execution_strategy": result.dict(),
        "messages": state["messages"]
    }
