You are analysing a half-completed multi-agent ADK (Agent Development Kit) system designed to automatically process client email requests and modify Kong Declarative Configuration YAML files.

The purpose of this project is:
1. Parse incoming client emails describing new/updated/removed API mappings.
2. Extract all incoming/outgoing endpoint rows.
3. Identify which Kong YAML files need to be changed.
4. Recommend the correct action (add/modify/remove).
5. Apply the change to the YAML while validating via Kong deck API.

The system uses:
- Google ADK sequential agents
- FastMCP tools for file scanning + YAML validation
- LLM agents for semantic reasoning
- A multi-step workflow managed by a root manager agent

====================================
WHAT HAS BEEN IMPLEMENTED SO FAR
====================================

1. **Project structure**
   - `kong_agent/agent.py` with root SequentialAgent
   - `kong_agent/tools/__init__.py` (FastMCP registry)
   - `kong_agent/tools/find_candidates.py` (scans directory and returns candidate file paths and snippets)
   - `kong_agent/subagents/email_extraction_agent/agent.py`
   - `kong_agent/subagents/service_pathfinder_agent/agent.py`

2. **EmailExtractionAgent**
   - Parses multi-row tables from client emails
   - Extracts columns:
        - Incoming Host
        - Incoming URI
        - Outgoing Host
        - Outgoing URI
   - Supports fallback free-form extraction
   - Outputs JSON list under `extracted_endpoints`

3. **ServicePathfinderAgent**
   - Receives `extracted_endpoints`
   - Uses MCP tool `find_candidate_kong_files`
   - Applies heuristics:
       - Folder name matches (e.g., URLs containing “payments” → payments folder)
       - Path prefix detection (e.g., `/ibng/nfr`)
       - Host/path similarity matching
   - Outputs candidate YAML files under `candidate_files`

4. **MCP Tool: find_candidate_kong_files**
   - Walks nested kong declarative folder
   - Does NOT load whole YAML files
   - Returns:
       - path
       - matching reason
       - surrounding text snippet

5. **Debugging support**
   - Suggested `DebugPrinterAgent` to print intermediate outputs in the ADK web UI.

====================================
WHAT STILL NEEDS TO BE BUILT
====================================

You (AI code editor) must help finish the remaining stages:

❗ 1. **KongChangeRecommenderAgent**
   - Reads:
       - `extracted_endpoints`
       - `candidate_files`
   - Determines:
       - Should a service be added?
       - Should a route be added?
       - Should a plugin be added?
       - Should a route be split due to regex conditions? (e.g., uat(n1|n2|n3) → split out n4)
       - Should something be modified or removed?
   - Produces a structured “change plan” in JSON, e.g.:
        {
            "target_file": "...",
            "action": "add_route",
            "details": { ... }
        }

❗ 2. **KongFileModifierAgent**
   - Implements the change plan at the filesystem level.
   - Loads only the specific YAML file.
   - Applies modifications atomically.
   - Writes updated YAML.
   - Runs decK validation:
         deck validate -s updated.yml
   - Returns:
       - Success/fail
       - Diff summary

❗ 3. **Optional: KongTestSimulatorAgent**
   - Dry-run simulation to test if the changed route behaves correctly.

❗ 4. **Integration of all remaining agents**
   - Modify root SequentialAgent to:
        [ EmailExtractionAgent → ServicePathfinderAgent → KongChangeRecommenderAgent → KongFileModifierAgent → … ]

❗ 5. **Error handling & edge cases**
   - No candidate files found
   - Multiple candidate files
   - Conflicting endpoints
   - Duplicate hosts/paths
   - Malformed user email
   - YAML parsing errors

❗ 6. **Improve search heuristics**
   - Support approximate fuzzy matching for hostnames and paths
   - Understand existing Kong service structure:
       host, port, protocol, path, routes[*].paths, routes[*].hosts

====================================
WHAT THE AI CODE EDITOR SHOULD DO
====================================

Your goal is to:
- Understand the full architecture
- Inspect existing code
- Identify missing implementation
- Generate the next components needed
- Ensure naming, folder structure, imports, output_key usage, and ADK patterns remain consistent
- Maintain strict modularity: each step MUST use output_key to pass state forward
- Produce production-quality Python code for all missing agents, tools, handlers, and integration steps

Provide:
- Complete files
- Correct import paths
- ADK-compliant agent definitions
- YAML-safe modification logic
- decK validation integration
- Full reasoning chain encoded into agent instructions (not runtime)
- Best practices for stability and clarity

Start by scanning the repository and summarizing what is missing. Then begin implementing
the next logically required components in order (recommendation agent → modifier agent → etc.)
You are analysing a half-completed multi-agent ADK (Agent Development Kit) system designed to automatically process client email requests and modify Kong Declarative Configuration YAML files.

The purpose of this project is:
1. Parse incoming client emails describing new/updated/removed API mappings.
2. Extract all incoming/outgoing endpoint rows.
3. Identify which Kong YAML files need to be changed.
4. Recommend the correct action (add/modify/remove).
5. Apply the change to the YAML while validating via Kong deck API.

The system uses:
- Google ADK sequential agents
- FastMCP tools for file scanning + YAML validation
- LLM agents for semantic reasoning
- A multi-step workflow managed by a root manager agent

====================================
WHAT HAS BEEN IMPLEMENTED SO FAR
====================================

1. **Project structure**
   - `kong_agent/agent.py` with root SequentialAgent
   - `kong_agent/tools/__init__.py` (FastMCP registry)
   - `kong_agent/tools/find_candidates.py` (scans directory and returns candidate file paths and snippets)
   - `kong_agent/subagents/email_extraction_agent/agent.py`
   - `kong_agent/subagents/service_pathfinder_agent/agent.py`

2. **EmailExtractionAgent**
   - Parses multi-row tables from client emails
   - Extracts columns:
        - Incoming Host
        - Incoming URI
        - Outgoing Host
        - Outgoing URI
   - Supports fallback free-form extraction
   - Outputs JSON list under `extracted_endpoints`

3. **ServicePathfinderAgent**
   - Receives `extracted_endpoints`
   - Uses MCP tool `find_candidate_kong_files`
   - Applies heuristics:
       - Folder name matches (e.g., URLs containing “payments” → payments folder)
       - Path prefix detection (e.g., `/ibng/nfr`)
       - Host/path similarity matching
   - Outputs candidate YAML files under `candidate_files`

4. **MCP Tool: find_candidate_kong_files**
   - Walks nested kong declarative folder
   - Does NOT load whole YAML files
   - Returns:
       - path
       - matching reason
       - surrounding text snippet

5. **Debugging support**
   - Suggested `DebugPrinterAgent` to print intermediate outputs in the ADK web UI.

====================================
WHAT STILL NEEDS TO BE BUILT
====================================

You (AI code editor) must help finish the remaining stages:

❗ 1. **KongChangeRecommenderAgent**
   - Reads:
       - `extracted_endpoints`
       - `candidate_files`
   - Determines:
       - Should a service be added?
       - Should a route be added?
       - Should a plugin be added?
       - Should a route be split due to regex conditions? (e.g., uat(n1|n2|n3) → split out n4)
       - Should something be modified or removed?
   - Produces a structured “change plan” in JSON, e.g.:
        {
            "target_file": "...",
            "action": "add_route",
            "details": { ... }
        }

❗ 2. **KongFileModifierAgent**
   - Implements the change plan at the filesystem level.
   - Loads only the specific YAML file.
   - Applies modifications atomically.
   - Writes updated YAML.
   - Runs decK validation:
         deck validate -s updated.yml
   - Returns:
       - Success/fail
       - Diff summary

❗ 3. **Optional: KongTestSimulatorAgent**
   - Dry-run simulation to test if the changed route behaves correctly.

❗ 4. **Integration of all remaining agents**
   - Modify root SequentialAgent to:
        [ EmailExtractionAgent → ServicePathfinderAgent → KongChangeRecommenderAgent → KongFileModifierAgent → … ]

❗ 5. **Error handling & edge cases**
   - No candidate files found
   - Multiple candidate files
   - Conflicting endpoints
   - Duplicate hosts/paths
   - Malformed user email
   - YAML parsing errors

❗ 6. **Improve search heuristics**
   - Support approximate fuzzy matching for hostnames and paths
   - Understand existing Kong service structure:
       host, port, protocol, path, routes[*].paths, routes[*].hosts

====================================
WHAT THE AI CODE EDITOR SHOULD DO
====================================

Your goal is to:
- Understand the full architecture
- Inspect existing code
- Identify missing implementation
- Generate the next components needed
- Ensure naming, folder structure, imports, output_key usage, and ADK patterns remain consistent
- Maintain strict modularity: each step MUST use output_key to pass state forward
- Produce production-quality Python code for all missing agents, tools, handlers, and integration steps

Provide:
- Complete files
- Correct import paths
- ADK-compliant agent definitions
- YAML-safe modification logic
- decK validation integration
- Full reasoning chain encoded into agent instructions (not runtime)
- Best practices for stability and clarity

Start by scanning the repository and summarizing what is missing. Then begin implementing
the next logically required components in order (recommendation agent → modifier agent → etc.)