import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from app.tools import check_delivery_status, get_business_metrics, escalate_issue, scan_delayed_orders

# Load environment variables
load_dotenv()

from app.tools import check_delivery_status, get_business_metrics, escalate_issue

# --- TOOLS SETUP ---
@tool
def check_order(order_id: int):
    """Useful for checking the status, location, and delivery date of an order. 
    Input should be the order_id (integer)."""
    return check_delivery_status(order_id)

@tool
def check_revenue():
    """Useful for seeing the total revenue and best-selling products. 
    No input needed."""
    return get_business_metrics()

@tool
def alert_manager(reason: str):
    """Useful for escalating urgent issues like delays or anomalies to a human supervisor.
    Input is the reason for the alert."""
    return escalate_issue(reason)

@tool
def find_problems():
    """Useful for proactively scanning the database to find orders that are Delayed or Lost. 
    Use this when asked to 'check for anomalies' or 'scan for issues'."""
    return scan_delayed_orders()

tools = [check_order, check_revenue, alert_manager,find_problems]

# --- MODEL SETUP (FIXED) ---
if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY not found in .env file")

# UPDATED MODEL NAME: We use Llama 3.3 which is currently active
model = ChatGroq(model="llama-3.1-8b-instant", temperature=0)

# --- AGENT SETUP ---
agent_executor = create_react_agent(model, tools)

def run_agent(user_query: str):
    """
    Runs the agent with a user query and returns the final response.
    """
    print(f"🤖 User asks: {user_query}")
    
    inputs = {"messages": [("user", user_query)]}
    
    final_response = ""
    # We use stream_mode="values" to capture the full conversation state
    for chunk in agent_executor.stream(inputs, stream_mode="values"):
        last_message = chunk["messages"][-1]
        
        # Show tool usage
        if last_message.type == "tool":
            print(f"   🛠️  Agent Tool Output: {last_message.content}")
        
        # Capture final AI response
        if last_message.type == "ai" and not last_message.tool_calls:
            final_response = last_message.content
            
    return final_response