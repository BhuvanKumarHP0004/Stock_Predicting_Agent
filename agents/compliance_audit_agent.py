import os
from typing import Dict, Any
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from agents.state import AgentState

class ComplianceAudit(BaseModel):
    passed: bool = Field(description="Whether the trade passes regulatory and compliance checks")
    reason: str = Field(description="Reason for failure (or 'Passed' if successful)")

def compliance_audit_node(state: AgentState) -> Dict[str, Any]:
    print("[Compliance Agent] Running Regulatory & Compliance Checks...")
    
    decision = state.get("trade_decision", {})
    strategy = state.get("execution_strategy", {})
    
    if decision.get("action") == "HOLD":
        audit = {"passed": True, "reason": "No trade to audit."}
        return {"compliance_check": audit, "messages": state["messages"]}
    
    if not os.environ.get("GEMINI_API_KEY"):
        audit = {"passed": True, "reason": "Passed Mock"}
        return {"compliance_check": audit, "messages": state["messages"] + ["Compliance mocked."]}
        
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.environ.get("GEMINI_API_KEY"))
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a Chief Compliance Officer. Review the proposed trade and execution strategy. Ensure the amount isn't suspiciously large (> 5000 shares) and the strategy isn't manipulative. Output whether it passes and the reason."),
        ("user", "Trade Decision: {decision}\nStrategy: {strategy}")
    ])
    
    chain = prompt | llm.with_structured_output(ComplianceAudit)
    result = chain.invoke({"decision": str(decision), "strategy": str(strategy)})
    
    status_msg = "passed" if result.passed else f"failed ({result.reason})"
    state["messages"].append(f"Compliance check {status_msg}.")
    
    return {
        "compliance_check": result.dict(),
        "messages": state["messages"]
    }
