"""
GitHub Support MCP Server
Exposes 3 tools via MCP protocol using fastmcp.

Run this server:
    python src/mcp_server/github_mcp_server.py

Agents call these tools via MCP client.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from fastmcp import FastMCP
from src.tools.tool_functions import (
    check_service_status,
    get_prior_case_history,
    create_escalation,
)

# ── Create MCP server instance ────────────────────────────────────────────────
mcp = FastMCP(
    name="github-support-tools",
    instructions=(
        "Tools for GitHub support resolution. "
        "Use check_platform_status first for any 'GitHub is broken' complaint. "
        "Use get_case_history to detect repeated failures needing escalation. "
        "Use escalate_case when human review is required."
    )
)


# ── MCP Tool 1: Platform Status ───────────────────────────────────────────────

@mcp.tool()
def check_platform_status(component: str = "") -> dict:
    """
    Check current GitHub platform health and active incidents.

    Call this FIRST for any complaint that GitHub itself is not working.
    Returns degraded components, active incidents, and a reasoning hint.

    Args:
        component: Optional service name to filter e.g. 'REST API',
                   'GitHub Actions'. Leave empty to get all services.
    """
    result = check_service_status(component if component else None)
    return {
        "platform_issue_detected": result["platform_issue_detected"],
        "degraded_components": [
            {"component": d["component"], "status": d["status"], "region": d["region"]}
            for d in result["degraded_components"]
        ],
        "active_incidents": [
            {"id": i["incident_id"], "title": i["title"],
             "severity": i["severity"], "status": i["status"]}
            for i in result["active_incidents"]
        ],
        "reasoning_hint": result["reasoning_hint"]
    }


# ── MCP Tool 2: Case History ──────────────────────────────────────────────────

@mcp.tool()
def get_case_history(case_id: str) -> dict:
    """
    Retrieve prior support events for a case.

    Use this to detect repeated unresolved issues.
    If agent_attempts >= 3 and still unresolved, escalation is recommended.

    Args:
        case_id: The support case ID e.g. 'CASE-703'
    """
    result = get_prior_case_history(case_id)
    return {
        "case_id": result["case_id"],
        "case_title": result["case_title"],
        "agent_attempts": result["agent_attempts"],
        "customer_replies": result["customer_replies"],
        "escalation_recommended": result["escalation_recommended"],
        "events_summary": [
            {"type": e["event_type"], "actor": e["actor"],
             "timestamp": e["timestamp"], "notes": e["notes"]}
            for e in result["events"]
        ],
        "reasoning_hint": result["reasoning_hint"]
    }


# ── MCP Tool 3: Escalate Case ─────────────────────────────────────────────────

@mcp.tool()
def escalate_case(case_id: str, reason: str, findings_summary: str) -> dict:
    """
    Create an escalation artifact for human expert review.

    Call this when:
    - 3 or more prior attempts are unresolved
    - SAML enterprise configuration issues
    - Billing anomalies needing manual review
    - Any case beyond standard resolution steps

    Args:
        case_id: The support case ID e.g. 'CASE-703'
        reason: Why this case is being escalated (1-2 sentences)
        findings_summary: Key findings from investigation (1-3 sentences)
    """
    result = create_escalation(
        case_id=case_id,
        reason=reason,
        findings={"summary": findings_summary}
    )
    return {
        "escalation_id": result["escalation_id"],
        "case_id": result["case_id"],
        "assigned_to": result["assigned_to"],
        "escalated_at": result["escalated_at"],
        "reason": result["escalation_reason"],
        "reasoning_hint": result["reasoning_hint"]
    }


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Starting GitHub Support MCP Server...")
    print("Tools exposed: check_platform_status, get_case_history, escalate_case")
    mcp.run(transport="stdio")