import os
import yaml
import re
from typing import Dict, List, Optional, Any, Tuple
from pydantic import BaseModel

class ServiceNode(BaseModel):
    name: str
    host: str
    file_path: str
    routes: List['RouteNode'] = []
    plugins: List[Dict[str, Any]] = []

class RouteNode(BaseModel):
    name: Optional[str]
    paths: List[str]
    hosts: List[str] = []
    regex_priority: int = 0
    strip_path: bool = True
    plugins: List[Dict[str, Any]] = []

class KongEntityGraph:
    def __init__(self):
        self.services: Dict[str, ServiceNode] = {} # Map service name -> Node
        self.services_by_host: Dict[str, List[ServiceNode]] = {} # Map host -> [Nodes]
        self.file_map: Dict[str, List[str]] = {} # Map file_path -> [Service Names]

    def build_graph(self, root_dir: str):
        """Scans all YAML files in root_dir and builds the graph."""
        self.services = {}
        self.services_by_host = {}
        self.file_map = {}

        for root, _, files in os.walk(root_dir):
            for filename in files:
                if filename.endswith(('.yml', '.yaml')):
                    filepath = os.path.join(root, filename)
                    self._parse_file(filepath)

    def _parse_file(self, filepath: str):
        try:
            with open(filepath, 'r') as f:
                data = yaml.safe_load(f)
            
            if not data or 'services' not in data:
                return

            for svc_data in data.get('services', []):
                if not isinstance(svc_data, dict):
                    continue
                
                name = svc_data.get('name')
                host = svc_data.get('host')
                
                if not name or not host:
                    continue

                service_node = ServiceNode(
                    name=name,
                    host=host,
                    file_path=filepath,
                    plugins=svc_data.get('plugins', [])
                )

                # Parse routes
                for route_data in svc_data.get('routes', []):
                    route_node = RouteNode(
                        name=route_data.get('name'),
                        paths=route_data.get('paths', []),
                        hosts=route_data.get('hosts', []),
                        regex_priority=route_data.get('regex_priority', 0),
                        strip_path=route_data.get('strip_path', True),
                        plugins=route_data.get('plugins', [])
                    )
                    service_node.routes.append(route_node)

                # Indexing
                self.services[name] = service_node
                
                if host not in self.services_by_host:
                    self.services_by_host[host] = []
                self.services_by_host[host].append(service_node)

                if filepath not in self.file_map:
                    self.file_map[filepath] = []
                self.file_map[filepath].append(name)

        except Exception as e:
            print(f"Error parsing {filepath}: {e}")

    def find_service(self, outgoing_host: str, outgoing_path: Optional[str] = None) -> List[ServiceNode]:
        """
        Finds services matching the outgoing host.
        If outgoing_path is provided, could be used for more specific matching (future).
        """
        # 1. Exact host match
        if outgoing_host in self.services_by_host:
            return self.services_by_host[outgoing_host]
        
        # 2. Partial host match (simple containment)
        matches = []
        for host, services in self.services_by_host.items():
            if outgoing_host in host or host in outgoing_host:
                matches.extend(services)
        
        return matches

        return matches

    def find_route(self, path: str):
        """Find routes that match the given path (exact or prefix)."""
        matches = []
        for svc in self.services.values():
            for route in svc.routes:
                for r_path in route.paths:
                    # Check for exact match or prefix match
                    if path == r_path or path.startswith(r_path) or r_path.startswith(path):
                        matches.append((svc, route))
        return matches

    def find_route_fuzzy(self, path: str, min_prefix_len: int = 5):
        """Find routes that share a significant common prefix with the given path."""
        matches = []
        for svc in self.services.values():
            for route in svc.routes:
                for r_path in route.paths:
                    # Calculate common prefix
                    common = os.path.commonprefix([path, r_path])
                    if len(common) >= min_prefix_len:
                        matches.append((svc, route, len(common)))
        
        # Sort by match length descending
        matches.sort(key=lambda x: x[2], reverse=True)
        return [(m[0], m[1]) for m in matches]

    def suggest_file_location(self, service_name: str, outgoing_host: str) -> str:
        """
        Suggests a file path for a new service.
        Heuristics:
        1. Check if outgoing_host matches any existing folder names.
        2. Check if service_name matches any existing folder names.
        3. Default to a 'common' or 'services' folder if nothing else matches.
        """
        # Extract keywords
        keywords = set()
        keywords.add(service_name.lower())
        if outgoing_host:
            parts = re.split(r'[-.]', outgoing_host)
            for part in parts:
                if len(part) > 3 and part not in ['svc', 'com', 'internal', 'external']:
                    keywords.add(part.lower())

        best_folder = None
        best_score = 0

        # Scan known file paths to find folders
        known_folders = set(os.path.dirname(p) for p in self.file_map.keys())

        for folder in known_folders:
            folder_name = os.path.basename(folder).lower()
            score = 0
            for keyword in keywords:
                if keyword in folder_name:
                    score += 1
            
            if score > best_score:
                best_score = score
                best_folder = folder
        
        if best_folder:
            # Create a filename based on service name
            return os.path.join(best_folder, f"{service_name}.yml")
        
        # Fallback: if we have any files, pick the first folder, else return None
        if known_folders:
            return os.path.join(list(known_folders)[0], f"{service_name}.yml")
            
        return f"kong-declarative/services/{service_name}.yml"
