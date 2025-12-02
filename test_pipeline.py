
import sys
import os

# Add the current directory to sys.path to make sure we can import kong_agent
sys.path.append(os.getcwd())

from kong_agent.agent import root_agent

def main():
    print("Running Kong Agent Pipeline Test...")
    
    # Sample email content
    sample_email = """
    Subject: Add new payment route
    
    Hi team,
    
    Please add the following mapping for the payments service:
    
    Incoming Host | Incoming URI | Outgoing Host | Outgoing URI
    api.example.com | /payments/v1 | internal-payments.svc | /v1
    
    Thanks,
    Alice
    """
    
    print(f"Input Email:\n{sample_email}\n")
    
    try:
        # Run the agent
        # Note: The input key for the first agent (EmailExtractionAgent) is 'user_email'
        # But SequentialAgent usually takes a string or a dict. 
        # Let's check how SequentialAgent expects input. 
        # Assuming it passes the input to the first agent.
        
        result = root_agent.run_live({"user_email": sample_email})
        
        print("\n=== Pipeline Result ===\n")
        print(result)
        
    except Exception as e:
        print(f"\nError running pipeline: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
