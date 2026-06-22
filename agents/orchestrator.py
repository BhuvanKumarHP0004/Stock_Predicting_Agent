from langgraph.graph import StateGraph, END
from typing import Dict, Any

from agents.state import AgentState
from agents.analyst_agent import analyst_node
from agents.risk_management_agent import risk_management_node
from agents.reasoning_decision_agent import reasoning_decision_node
from agents.execution_strategy_agent import execution_strategy_node
from agents.compliance_audit_agent import compliance_audit_node

def build_orchestrator():
    # Define a new graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("analyst", analyst_node)
    workflow.add_node("risk_management", risk_management_node)
    workflow.add_node("reasoning", reasoning_decision_node)
    workflow.add_node("strategy", execution_strategy_node)
    workflow.add_node("compliance", compliance_audit_node)
    
    # Define edges (The flow of the trading architecture)
    workflow.set_entry_point("analyst")
    workflow.add_edge("analyst", "risk_management")
    workflow.add_edge("risk_management", "reasoning")
    workflow.add_edge("reasoning", "strategy")
    workflow.add_edge("strategy", "compliance")
    
    # After compliance, we either execute or end
    # For LangGraph 0.0.26+, we can use conditional edges, or just a direct edge for now
    # We will simulate the execution outside the graph or at the end
    workflow.add_edge("compliance", END)
    
    # Compile the graph
    app = workflow.compile()
    return app
