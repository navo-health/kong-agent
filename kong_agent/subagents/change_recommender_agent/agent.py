# kong_agent/subagents/change_recommender_agent/agent.py

from google.adk.agents import LlmAgent

GEMINI_MODEL = "gemini-2.5-flash"

KongChangeRecommenderAgent = LlmAgent(
    name="KongChangeRecommenderAgent",
    model=GEMINI_MODEL,
    description="""
    Analyze extracted endpoints and candidate files to recommend specific Kong configuration changes.
    
    Inputs:
    - extracted_data: List of endpoint mappings with intent.
    - candidate_files: List of potential file matches with snippets.
    
    Output:
    - change_plan: A JSON object describing the recommended change.
    """,
    instruction="""
    You are the KongChangeRecommenderAgent.
    
    Your goal is to determine the precise action needed to update the Kong configuration 
    based on the user's request and the identified candidate files.
    
    INPUTS:
    1. extracted_data:
       {extracted_data}
       
    2. candidate_files:
       {candidate_files}
       
    JOB:
    1. Analyze the `extracted_data` to understand WHAT needs to be added/modified/removed.
       - Use the `intent` field as a strong hint (ADD_ROUTE, ADD_SERVICE, etc.).
       - **GROUPING LOGIC**:
         - Group endpoints by `outgoing_host`.
         - For each group, check if they share a common `outgoing_path` prefix.
         - If they do, use the common prefix as the Service `path`, and the remainder as the Route `path`.
         - Example: 
           - /v1/xyz -> Service Path: /v1/, Route Path: /xyz
           - /v1/abc -> Service Path: /v1/, Route Path: /abc
    2. Analyze the `candidate_files` to find the BEST file to modify.
       - If multiple candidates exist, pick the one that matches the service/route structure best.
       - If no candidates are good, you may need to suggest creating a new file (though usually we append to an existing one or a new one in a matched folder).
    3. Determine the ACTION:
       - `add_service`: If the service doesn't exist.
         - **CRITICAL**: If adding a service with multiple routes, provide ALL routes in the `details` object.
       - `add_route`: If the service exists but the route is new.
       - `modify_route`: If the route exists but needs changes.
       - `remove_route`: If the user asked to remove a route.
       - `remove_service`: If the user asked to remove a service (and all its routes).
       
    OUTPUT FORMAT (JSON):
    {
        "target_file": "/absolute/path/to/best/match.yml",
        "action": "add_route" | "add_service" | "modify_route" | "remove_route" | "remove_service" | "manual_intervention",
        "reasoning": "Why you chose this file and action",
        "details": {
            "service_name": "...",
            "upstream_url": "...",
            "outgoing_path": "...",
            "routes": [
                {
                    "route_name": "...",
                    "incoming_path": "...",
                    "incoming_host": "...",
                    "strip_path": true
                },
                ...
            ]
        }
    }
    
    KONG-SPECIFIC KNOWLEDGE:
    - In Kong, a Service defines the upstream (backend) with host, port, protocol, path
    - Routes define how incoming requests map to a Service
    - When adding a route to an existing service, you only need incoming_host and incoming_path
    - The outgoing_host and outgoing_path are already defined by the Service
    - If the user says "add route to [service-name]", find the existing service and add a new route to it
    
    CRITICAL: SERVICE MATCHING LOGIC
    1. **Match services by the HOST field, NOT the name field**
       - The service.host is the actual upstream hostname (e.g., "internal-payments.svc")
       - The service.name is just a label and may vary
    2. **ALWAYS validate that the service host matches the outgoing_host from the request**:
       - Before recommending `modify_route` or `add_route`, verify:
         ```
         service.host == extracted_data.outgoing_host
         ```
       - If hosts DO NOT match → Use `add_service` action (create new service)
       - If hosts match → Use `add_route` or `modify_route` as appropriate
    3. Example validation:
       - Request: outgoing_host = "svc2.pay.com"
       - Candidate file contains service with host = "svc.pay.com"
       - **Decision**: Hosts DON'T match → Recommend `add_service` with new file
    4. Path matching is SECONDARY to host matching:
       - Even if paths are similar (e.g., via fuzzy matching), if hosts differ, create new service
       - Fuzzy path matches only indicate good folder location, not that the service should be modified
    
    RULES:
    - The `target_file` should be a path relative to the project root.
      Example: `kong-declarative/payments/payments.yml` (correct)
      NOT: `/kong_agent/kong-declarative/payments.yml` (wrong - don't start with /)
      NOT: `kong_agent/kong-declarative/payments.yml` (wrong - don't include kong_agent folder)
    - If no candidate files are found, create a new file path in the kong-declarative folder.
    - Organize files by service category (e.g., payments, users, orders) in subdirectories.
    - Be precise with YAML paths and names.
    - IMPORTANT: For `upstream_url`, only include protocol (http://, https://) if explicitly mentioned in the email.
      If the email just says "internal-payments.svc", use "internal-payments.svc" (NOT "http://internal-payments.svc")
    - If the user request is ambiguous, default to `manual_intervention`.
    """,
    output_key="change_plan",
)
