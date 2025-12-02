import os
import yaml
import subprocess
from typing import Dict, Any
from fastmcp import FastMCP

mcp = FastMCP()

def apply_kong_change(
    target_file: str,
    action: str,
    details: Dict[str, Any]
):
    """
    Apply a change to a Kong declarative YAML file and validate it.
    
    Args:
        target_file: Absolute path to the YAML file.
        action: One of 'add_route', 'add_service', 'modify_route', 'remove_route', 'remove_service'.
        details: Dictionary containing service_name, route_name, incoming_path, outgoing_path, etc.
        
    Returns:
        dict: {
            "success": bool,
            "message": str,
            "diff": str
        }
    """
    
    # Convert relative paths to absolute paths
    if not os.path.isabs(target_file):
        # Get the current working directory (where adk web is running)
        cwd = os.getcwd()
        target_file = os.path.join(cwd, target_file)
    
    # Ensure the directory exists
    target_dir = os.path.dirname(target_file)
    if target_dir and not os.path.exists(target_dir):
        os.makedirs(target_dir, exist_ok=True)
    
    if not os.path.exists(target_file):
        # Create file if it doesn't exist (basic skeleton)
        with open(target_file, 'w') as f:
            yaml.dump({"_format_version": "1.1", "services": []}, f,
                     default_flow_style=False,
                     sort_keys=False,
                     indent=2,
                     allow_unicode=True)
            
    try:
        with open(target_file, 'r') as f:
            data = yaml.safe_load(f) or {}
            
        if "services" not in data:
            data["services"] = []
            
        services = data["services"]
        
        # Helper to find service
        service = next((s for s in services if s.get("name") == details.get("service_name")), None)
        
        if action == "add_service":
            if service:
                return {"success": False, "message": f"Service {details.get('service_name')} already exists."}
            
            # Parse upstream_url to extract host, port, protocol, path
            upstream_url = details.get("upstream_url", "")
            protocol = None
            host = ""
            port = None
            path = details.get("outgoing_path", "/")
            
            if upstream_url:
                # Parse URL like "http://internal-payments.svc" or "http://internal-payments.svc:5001"
                if "://" in upstream_url:
                    protocol, rest = upstream_url.split("://", 1)
                    if ":" in rest and "/" not in rest.split(":")[1]:
                        host, port_str = rest.split(":", 1)
                        port = int(port_str)
                    else:
                        host = rest.split("/")[0].split(":")[0]
                else:
                    host = upstream_url.split(":")[0]
                    if ":" in upstream_url:
                        port = int(upstream_url.split(":")[1])
            
            new_service = {
                "name": details.get("service_name"),
                "host": host,
                "path": path,
            }
            
            # Only add port and protocol if explicitly provided
            if port is not None:
                new_service["port"] = port
            if protocol is not None:
                new_service["protocol"] = protocol
            
            new_service["routes"] = []
            
            # Handle list of routes
            routes_to_add = details.get("routes", [])
            
            # Backward compatibility: if single route details are provided
            if not routes_to_add and details.get("route_name") and details.get("incoming_path"):
                routes_to_add.append({
                    "route_name": details.get("route_name"),
                    "incoming_path": details.get("incoming_path"),
                    "incoming_host": details.get("incoming_host"),
                    "strip_path": True
                })

            for route_detail in routes_to_add:
                 new_route = {
                    "name": route_detail.get("route_name"),
                    "paths": [route_detail.get("incoming_path")],
                    "strip_path": route_detail.get("strip_path", True)
                 }
                 if route_detail.get("incoming_host"):
                     new_route["hosts"] = [route_detail.get("incoming_host")]
                 
                 new_service["routes"].append(new_route)
            
            services.append(new_service)
            service = new_service # Set for route addition if needed
            
        if action in ["add_route", "modify_route"]:
            if not service:
                 # If service doesn't exist for add_route, maybe auto-create or fail? 
                 # For now, let's auto-create if we have upstream_url, else fail.
                 if details.get("upstream_url"):
                     # Parse upstream_url
                     upstream_url = details.get("upstream_url", "")
                     protocol = None
                     host = ""
                     port = None
                     path = details.get("outgoing_path", "/")
                     
                     if upstream_url:
                         if "://" in upstream_url:
                             protocol, rest = upstream_url.split("://", 1)
                             if ":" in rest and "/" not in rest.split(":")[1]:
                                 host, port_str = rest.split(":", 1)
                                 port = int(port_str)
                             else:
                                 host = rest.split("/")[0].split(":")[0]
                         else:
                             host = upstream_url.split(":")[0]
                             if ":" in upstream_url:
                                 port = int(upstream_url.split(":")[1])
                     
                     new_service = {
                        "name": details.get("service_name"),
                        "host": host,
                        "path": path,
                     }
                     
                     # Only add port and protocol if explicitly provided
                     if port is not None:
                         new_service["port"] = port
                     if protocol is not None:
                         new_service["protocol"] = protocol
                     
                     new_service["routes"] = []
                     services.append(new_service)
                     service = new_service
                 else:
                    return {"success": False, "message": f"Service {details.get('service_name')} not found and no upstream_url provided."}

            routes = service.get("routes", [])
            route = next((r for r in routes if r.get("name") == details.get("route_name")), None)
            
            if action == "add_route":
                # Handle list of routes
                routes_to_add = details.get("routes", [])
                
                # Backward compatibility
                if not routes_to_add and details.get("route_name") and details.get("incoming_path"):
                    routes_to_add.append({
                        "route_name": details.get("route_name"),
                        "incoming_path": details.get("incoming_path"),
                        "incoming_host": details.get("incoming_host"),
                        "strip_path": True,
                        "plugins": details.get("plugins")
                    })

                for route_detail in routes_to_add:
                    route_name = route_detail.get("route_name")
                    # Check if route exists
                    if any(r.get("name") == route_name for r in routes):
                        print(f"Warning: Route {route_name} already exists, skipping.")
                        continue

                    new_route = {
                        "name": route_name,
                        "paths": [route_detail.get("incoming_path")],
                        "strip_path": route_detail.get("strip_path", True)
                    }
                    
                    if route_detail.get("incoming_host"):
                        new_route["hosts"] = [route_detail.get("incoming_host")]
                    
                    if route_detail.get("plugins"):
                        new_route["plugins"] = route_detail.get("plugins")
                        
                    routes.append(new_route)
                
                service["routes"] = routes
                
            elif action == "modify_route":
                if not route:
                    return {"success": False, "message": f"Route {details.get('route_name')} not found."}
                
                # Update fields
                if details.get("incoming_path"):
                    route["paths"] = [details.get("incoming_path")]
                if details.get("incoming_host"):
                    route["hosts"] = [details.get("incoming_host")]
                if details.get("plugins"):
                    route["plugins"] = details.get("plugins")
                    
        elif action == "remove_route":
            if service:
                routes = service.get("routes", [])
                service["routes"] = [r for r in routes if r.get("name") != details.get("route_name")]
                
        elif action == "remove_service":
            if service:
                services.remove(service)
            else:
                return {"success": False, "message": f"Service {details.get('service_name')} not found."}

        # Write back
        with open(target_file, 'w') as f:
            yaml.dump(data, f, 
                     default_flow_style=False,
                     sort_keys=False, 
                     indent=2,
                     allow_unicode=True)
            
        # Validate with deck
        # Check if deck is installed
        try:
            subprocess.run(["deck", "validate", "-s", target_file], check=True, capture_output=True)
            validation_msg = "Validation successful."
        except FileNotFoundError:
            validation_msg = "deck CLI not found, skipping validation."
        except subprocess.CalledProcessError as e:
            return {"success": False, "message": f"deck validation failed: {e.stderr.decode()}"}

        return {"success": True, "message": f"Applied {action} successfully. {validation_msg}"}

    except Exception as e:
        return {"success": False, "message": str(e)}

# Register with FastMCP
mcp.tool()(apply_kong_change)
