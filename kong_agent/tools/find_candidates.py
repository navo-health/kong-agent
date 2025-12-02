import os
from typing import List, Dict, Any
from fastmcp import FastMCP
from kong_agent.tools.entity_graph import KongEntityGraph

mcp = FastMCP()

# Initialize graph once (or per call if needed, but caching is better)
# For now, we'll rebuild it per call to ensure freshness, as the agent might modify files.
# In a long-running server, we'd want to watch for file changes.

def find_candidate_kong_files(
    base_folder: str,
    incoming_endpoints: List[Dict[str, Any]],
    outgoing_endpoints: List[Dict[str, Any]],
    max_snippets: int = 5
):
    """
    Smart search tool that finds likely Kong YAML files for modification using a Graph approach.
    
    Args:
        base_folder: Root directory of Kong declarative config.
        incoming_endpoints: List of dicts with 'incoming_path', 'incoming_host'.
        outgoing_endpoints: List of dicts with 'outgoing_path', 'outgoing_host'.
        max_snippets: Max number of candidates to return.
    """
    
    graph = KongEntityGraph()
    graph.build_graph(base_folder)
    
    candidates = {} # path -> {score, reasons, snippets}

    # Helper to add candidate
    def add_candidate(path, score_add, reason, snippet):
        if path not in candidates:
            candidates[path] = {"path": path, "score": 0, "reasons": [], "snippets": []}
        candidates[path]["score"] += score_add
        candidates[path]["reasons"].append(reason)
        candidates[path]["snippets"].append(snippet)

    # 1. Search by Outgoing Host (Existing Services)
    for ep in outgoing_endpoints:
        out_host = ep.get("outgoing_host")
        if not out_host:
            continue
            
        services = graph.find_service(out_host)
        for svc in services:
            add_candidate(
                svc.file_path, 
                100, 
                f"exact_service_match:{svc.name}", 
                f"Service: {svc.name} -> host: {svc.host}"
            )

    # 2. Search by Incoming Path (Prefix & Fuzzy)
    path = None
    for ep in incoming_endpoints:
        if ep.get("incoming_path"):
            path = ep.get("incoming_path")
            break
            
    if path:
        # Exact/Prefix match
        matches = graph.find_route(path)
        for svc, route in matches:
            add_candidate(
                svc.file_path,
                100,
                f"route_path_match:{route.name}",
                f"Service: {svc.name} (host: {svc.host}) -> Route: {route.name} (Path: {route.paths})"
            )
            
        # Fuzzy match (for regex subsets)
        fuzzy_matches = graph.find_route_fuzzy(path, min_prefix_len=8)
        for svc, route in fuzzy_matches:
            add_candidate(
                svc.file_path,
                80, # Slightly lower score than exact match
                f"fuzzy_route_path_match:{route.name}",
                f"Service: {svc.name} (host: {svc.host}) -> Route: {route.name} (Path: {route.paths})"
            )

    # 3. New Service Location Heuristics
    # If we haven't found a strong match, we might be adding a new service.
    # Check where it *should* go.
    for ep in outgoing_endpoints:
        out_host = ep.get("outgoing_host")
        # We also need a service name hint, but we might not have it here easily.
        # We'll use the host as a proxy for the service name.
        if out_host:
            # Try to guess a service name from the host
            # e.g. internal-payments.svc -> payments
            parts = out_host.split('.')
            svc_name_guess = parts[0]
            if svc_name_guess in ['internal', 'external'] and len(parts) > 1:
                svc_name_guess = parts[1]
            
            suggested_path = graph.suggest_file_location(svc_name_guess, out_host)
            if suggested_path:
                # If the file exists, boost it. If it doesn't, we can't really return it as a "candidate file to read"
                # unless we want to suggest creating it.
                # For this tool, we return existing files.
                if os.path.exists(suggested_path):
                    add_candidate(
                        suggested_path,
                        20,
                        f"folder_heuristic:{out_host}",
                        f"Suggested location for {out_host}"
                    )
                else:
                    # It's a new file proposal. We can return it with a special flag?
                    # Or maybe the agent handles "no candidates found" by creating a new file.
                    pass
    # 4. Search by Service Name (if provided)
    # This is critical for REMOVE_SERVICE operations where we only have the name.
    for ep in incoming_endpoints + outgoing_endpoints:
        svc_name = ep.get("service_name")
        if svc_name:
            # Check if this service exists in the graph
            if svc_name in graph.services:
                svc_node = graph.services[svc_name]
                add_candidate(
                    svc_node.file_path,
                    150, # Highest priority
                    f"exact_service_name_match:{svc_name}",
                    f"Service Name: {svc_name}"
                )

    # 5. Search by Route Name (if provided)
    for ep in incoming_endpoints + outgoing_endpoints:
        route_name = ep.get("route_name")
        if route_name:
            # Iterate all services and routes to find match
            for svc_name, svc_node in graph.services.items():
                for route in svc_node.routes:
                    if route.name == route_name:
                        add_candidate(
                            svc_node.file_path,
                            150,
                            f"exact_route_name_match:{route_name}",
                            f"Service: {svc_name} -> Route: {route_name}"
                        )
    sorted_candidates = sorted(candidates.values(), key=lambda x: x['score'], reverse=True)
    return sorted_candidates[:max_snippets]

mcp.tool()(find_candidate_kong_files)