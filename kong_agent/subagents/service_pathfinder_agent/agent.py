from google.adk.agents import LlmAgent
from kong_agent.tools import find_candidate_kong_files

GEMINI_MODEL = "gemini-2.5-flash"

ServicePathfinderAgent = LlmAgent(
    name="ServicePathfinderAgent",
    model=GEMINI_MODEL,
    description="""
    Determine which Kong declarative configuration YAML files are most likely 
    to require modification.

    Inputs expected from previous agents:
    - extracted_data (from EmailExtractionAgent), containing:
        [
            {
                "intent": "...",
                "incoming_host": "...",
                "incoming_path": "...",
                "outgoing_host": "...",
                "outgoing_path": "...",
                ...
            },
            ...
        ]

    This agent:
    - Calls FastMCP tool: find_candidate_kong_files
    - Uses only ENDPOINT DATA (not full YAMLs)
    - Applies human-like heuristics via KongEntityGraph:
        • Match folder names found inside endpoint URLs
        • Match incoming path prefixes (e.g., "/ibng/nfr")
        • Match outgoing hosts and paths
        • Find existing services with similar structure

    Outputs:
    - candidate_files: List of dicts:
        {
            "path": "...",
            "reason": "folder_match" | "content_match",
            "snippets": [ "...lines around match..." ]
        }
    """,
    instruction="""
    You are ServicePathfinderAgent.

    Your job is to decide where in the Kong declarative folder structure 
    a requested change should be made.

    IMPORTANT:
    • DO NOT inspect or request full YAML files.
    • Only use the small text snippets returned by the tool.
    • Use heuristics to identify the *best matching* file(s).

    Use the tool find_candidate_kong_files and pass:
        - base_folder: "kong-declarative"
        - incoming_endpoints: {extracted_data}
        - outgoing_endpoints: {extracted_data}

    Return all candidates. The next agent will decide how to modify them.
    """,
    tools=[find_candidate_kong_files],
    output_key="candidate_files",

)
