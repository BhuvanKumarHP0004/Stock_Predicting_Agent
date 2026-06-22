from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    # Data Ingestion Layer
    market_data: Dict[str, Any]
    news_data: List[Dict[str, Any]]
    fundamental_data: Dict[str, Any]
    alternative_data: Dict[str, Any]
    
    # Analysis Layer
    technical_analysis: Dict[str, Any]
    fundamental_analysis: Dict[str, Any]
    sentiment_analysis: Dict[str, Any]
    
    # Risk & Decision
    risk_assessment: Dict[str, Any]
    trade_decision: Dict[str, Any]
    
    # Execution & Compliance
    execution_strategy: Dict[str, Any]
    compliance_check: Dict[str, Any]
    
    # Post-Trade
    trade_result: Optional[Dict[str, Any]]
    
    # Metadata
    current_step: str
    messages: List[str]
