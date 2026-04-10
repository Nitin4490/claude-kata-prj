class MCPServer:
    def __init__(self):
        self.tools = {}

    def register_tool(self, name, func):
        self.tools[name] = func

    def call_tool(self, name, params):
        if name not in self.tools:
            return {"error": f"Tool {name} not found"}

        return self.tools[name](**params)


# Global MCP server
mcp_server = MCPServer()