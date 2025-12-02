from fastmcp import FastMCP

# Create and expose a MCP instance (the same one used by other tool modules)
mcp = FastMCP()

# Import submodules registering tools using this shared MCP instance
from .find_candidates import find_candidate_kong_files
from .modify_config import apply_kong_change

__all__ = [
    "mcp",
    "find_candidate_kong_files",
    "apply_kong_change",
]