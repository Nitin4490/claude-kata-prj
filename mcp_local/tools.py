from mcp_local.server import mcp_server
from tools.check_subscription import check_subscription
from tools.check_token import check_token
from tools.check_saml import check_saml


# Register tools
mcp_server.register_tool("check_subscription", check_subscription)
mcp_server.register_tool("check_token", check_token)
mcp_server.register_tool("check_saml", check_saml)