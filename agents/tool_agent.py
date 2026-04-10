from mcp_local.server import mcp_server
import mcp_local.tools


class ToolAgent:
    def run(self, case: dict):
        org_id = case.get("org_id", "org_1")

        # 🔹 Subscription Tool
        subscription = mcp_server.call_tool(
            "check_subscription",
            {"org_id": org_id}
        )

        # 🔹 Token Tool
        token = mcp_server.call_tool(
            "check_token",
            {"token_id": "token_1"}
        )

        # 🔹 SAML Tool
        saml = mcp_server.call_tool(
            "check_saml",
            {"org_id": org_id}
        )

        return {
            "type": "tool",
            "tools_used": [
                "check_subscription",
                "check_token",
                "check_saml"
            ],
            "subscription": subscription,
            "token": token,
            "saml": saml
        }