# kong_agent/subagents/email_extraction_agent/agent.py

from google.adk.agents import LlmAgent

GEMINI_MODEL = "gemini-2.5-flash"

EmailExtractionAgent = LlmAgent(
    name="EmailExtractionAgent",
    model=GEMINI_MODEL,
    description="""
    Extract structured endpoint mapping information from a client email.

    This agent parses:
      - Free-form email content describing new/update/remove requests
      - Tables containing multiple rows with columns:
            Incoming Host | Incoming URI | Outgoing Host | Outgoing URI

    Output format (list of dicts):
    [
        {
            "intent": "ADD_ROUTE" | "MODIFY_ROUTE" | "ADD_SERVICE" | "REMOVE_SERVICE",
            "service_name": "optional_inferred_name",
            "incoming_host": "...",
            "incoming_path": "...",
            "outgoing_host": "...",
            "outgoing_path": "...",
            "plugins": ["plugin_name", ...]
        },
        ...
    ]

    Requirements:
    - Extract ALL rows if a table is present
    - Lowercase hosts, preserve paths exactly
    - Trim whitespace
    - If table missing or incomplete, fallback to free-form extraction
    - Never invent data: only extract what's present
    - Infer INTENT based on keywords (e.g., "add", "update", "remove", "new route")
    """,
    instruction="""
    You are EmailExtractionAgent.

    Your job is to read the USER EMAIL TEXT provided by the user and extract ALL endpoint mappings described inside it, along with the INTENT of the change.

    EXPECTED OUTPUT:
    A JSON list of endpoint objects:
    [
        {
            "intent": "ADD_ROUTE" | "MODIFY_ROUTE" | "ADD_SERVICE" | "REMOVE_SERVICE",
            "service_name": "optional_inferred_name",
            "route_name": "optional_explicit_name",
            "incoming_host": "...",
            "incoming_path": "...",
            "outgoing_host": "...",
            "outgoing_path": "...",
            "plugins": ["plugin_name", ...]
        }
    ]

    EXTRACTION LOGIC:

    1) INTENT INFERENCE:
        - "Add new service", "New API" -> ADD_SERVICE
        - "Add route", "New path" -> ADD_ROUTE
        - "Update", "Change", "Modify" -> MODIFY_ROUTE
        - "Remove", "Delete", "Decommission" -> REMOVE_SERVICE

    2) TABLE MODE (preferred):
        - If the email includes a table (text, markdown, copied-from-outlook)
        - The headers will be similar to:
            Incoming Host | Incoming URI | Outgoing Host | Outgoing URI
        - Extract ALL ROWS into structured objects.

    3) FREE-FORM MODE:
        - If table is missing or incomplete:
            • Look for hostnames (e.g., api.dbs.com)
            • Look for URI paths starting with "/"
            • Identify which hosts are incoming vs outgoing based on phrasing.

    NORMALIZATION RULES:
    - Lowercase hosts (e.g., DUMMY.UAT.COM → dummy.uat.com)
    - Preserve paths exactly (case-sensitive)
    - Strip whitespace

    KONG-SPECIFIC RULES:
    - If the user mentions "add route to [service-name]" or "add another route to [service-name]":
      * The outgoing_host should be set to the service name mentioned
      * If outgoing_path is not specified, use "/" as default
      * Example: "Add route to internal-payments.svc" means outgoing_host = "internal-payments.svc"
    - If the user mentions a specific route name (e.g., "update route svc-pay-com-abc"), extract it as "route_name".
    - If only incoming host/path is provided, try to infer the service from context
    - For route additions, outgoing details may be minimal or omitted

    OUTPUT RULES:
    - Return ONLY a JSON list (no explanations)
    - If nothing is found, return an empty list []
    - If outgoing_host or outgoing_path cannot be determined, use null for those fields
    """,
    output_key="extracted_data",
)