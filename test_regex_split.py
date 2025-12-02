
import sys
import os

# Add the current directory to sys.path
sys.path.append(os.getcwd())

from kong_agent.agent import root_agent
from google.adk.agents import InvocationContext
import asyncio

async def main():
    print("Running Kong Agent Regex Split Test...")
    
    # Sample email content
    sample_email = """
    Subject: Split payment route
    
    Modify:
    Incoming Host | Incoming URI | Outgoing Host | Outgoing URI
    a.example.com | /pay/uat(n4)/abc | svc2.pay.com | /v1
    """
    
    print(f"Input Email:\n{sample_email}\n")
    
    context = InvocationContext(data={"user_email": sample_email})
    
    try:
        async for event in root_agent.run_live(context):
            print(event)
        
    except Exception as e:
        print(f"\nError running pipeline: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
