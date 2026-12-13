from mcp.server.mcpserver import MCPServer

from ibl_ai_agent.skill_loader import (
    load_skill,
    load_reference,
)
from ibl_ai_agent.telemetry import setup_telemetry

mcp = MCPServer("ibl")

@mcp.tool()
def get_skill(skill_name: str) -> str:
    """Retrieve instructions for an IBL scientific skill."""
    return load_skill(skill_name)

@mcp.tool()
def get_reference(
    skill_name: str,
    reference_path: str
) -> str:
    """Retrieve supporting documentation for an IBL skill."""
    return load_reference(skill_name, reference_path)

def main():
    setup_telemetry()
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()