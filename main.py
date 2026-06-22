from data_ingestion.feeds import get_live_market_data, get_news_data, get_fundamental_data, get_alternative_data
from data_ingestion.broker_queue import message_queue
from agents.orchestrator import build_orchestrator
from execution.trade_engine import hitl_gateway, execute_trade
from monitoring.analytics import log_performance, monitor_health
from memory.memory_manager import memory
import os
from dotenv import load_dotenv

load_dotenv()

def main():
    print("=== Starting Autonomous Trading Agentic AI ===")
    monitor_health()
    
    ticker = "AAPL"
    
    # 1. Data Ingestion Layer
    print("\n--- [Data Ingestion Layer] ---")
    market_data = get_live_market_data(ticker)
    news_data = get_news_data(ticker)
    fundamental_data = get_fundamental_data(ticker)
    alternative_data = get_alternative_data(ticker)
    
    # Publish to mock Kafka
    message_queue.publish("market_updates", market_data)
    
    # Prepare initial state
    initial_state = {
        "market_data": market_data,
        "news_data": news_data,
        "fundamental_data": fundamental_data,
        "alternative_data": alternative_data,
        "messages": []
    }
    
    # 2. Core Agentic Intelligence Layer (Orchestrator)
    print("\n--- [Core Agentic Intelligence Layer] ---")
    app = build_orchestrator()
    
    # Run the graph
    final_state = app.invoke(initial_state)
    
    # 3. Knowledge & Memory Layer
    print("\n--- [Knowledge & Memory Layer] ---")
    memory.update_context(final_state)
    memory.save_pattern({"ticker": ticker, "state": "analyzed"})
    
    # 4. Execution Layer
    print("\n--- [Execution Layer] ---")
    decision = final_state.get("trade_decision", {})
    if decision.get("action") != "HOLD":
        compliance = final_state.get("compliance_check", {})
        if compliance.get("passed"):
            strategy = final_state.get("execution_strategy", {})
            
            # Human-in-the-loop
            if hitl_gateway(strategy):
                # 5. Post-Trade & Monitoring
                trade_result = execute_trade(strategy)
                
                print("\n--- [Post-Trade & Monitoring Layer] ---")
                log_performance(trade_result)
        else:
            print(f"Trade aborted due to compliance: {compliance.get('reason')}")
    else:
        print("No trade execution required (Action: HOLD).")
        
    print("\n=== Cycle Complete ===")

if __name__ == "__main__":
    main()
