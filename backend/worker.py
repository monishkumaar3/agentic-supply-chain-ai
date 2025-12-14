import time
import os
from dotenv import load_dotenv

# 1. LOAD ENVIRONMENT VARIABLES IMMEDIATELY
load_dotenv()

# Debug: Print to see if it works (Don't share this output if it has real passwords)
print(f"DEBUG: Email Sender loaded as: {os.getenv('EMAIL_SENDER')}")

from app.agents.graph import run_agent

def start_watchdog():
    print("🚀 Proactive AI Watchdog started...")
    print("   (Press Ctrl+C to stop)")
    
    while True:
        print("\n--- ⏱️  Waking up Agent for Routine Scan ---")
        
        result = run_agent(
            "Scan for any delayed orders. If you find any, verify their status and escalate them immediately."
        )
        
        print(f"✅ Cycle Complete. Agent Report:\n{result}")
        
        # Sleep for 60 seconds
        time.sleep(60)

if __name__ == "__main__":
    start_watchdog()