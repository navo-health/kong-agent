
import sys
import os
import json

# Add the current directory to sys.path
sys.path.append(os.getcwd())

from kong_agent.tools.find_candidates import find_candidate_kong_files

def main():
    print("Testing host validation scenario...")
    
    # Mock data: request for svc2.pay.com (different from svc.pay.com)
    extracted_data = [
      {
        "intent": "MODIFY_ROUTE",
        "incoming_host": "a.example.com",
        "incoming_path": "/pay/uat(n4)/abc",
        "outgoing_host": "svc2.pay.com",  # Different host!
        "outgoing_path": "/v1",
        "plugins": []
      }
    ]
    
    base_folder = "kong-declarative"
    
    print(f"Input Data: {json.dumps(extracted_data, indent=2)}")
    print("\nExpected: Should find svc.pay.com.yml via fuzzy match,")
    print("but recommender should create NEW service due to host mismatch\n")
    
    candidates = find_candidate_kong_files(
        base_folder=base_folder,
        incoming_endpoints=extracted_data,
        outgoing_endpoints=extracted_data
    )
    
    print(f"Found {len(candidates)} candidates:")
    for c in candidates:
        print(f"  Path: {c['path']}, Score: {c['score']}")
        print(f"  Reasons: {c['reasons']}")
        print(f"  Snippets: {c['snippets']}")

if __name__ == "__main__":
    main()
