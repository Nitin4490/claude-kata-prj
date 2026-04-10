"""
Test MCP server tools by calling them directly (without subprocess).
This verifies tool logic before wiring into agents.
"""

import sys
sys.path.insert(0, '.')

from src.mcp_server.github_mcp_server import (
    check_platform_status,
    get_case_history,
    escalate_case,
)

print("=" * 55)
print("  MCP SERVER TOOL TESTS")
print("=" * 55)

# Test 1
print("\n[MCP Tool 1] check_platform_status()")
r = check_platform_status()
print(f"  Platform issue : {r['platform_issue_detected']}")
print(f"  Incidents      : {[i['title'] for i in r['active_incidents']]}")
print(f"  Hint           : {r['reasoning_hint']}")

# Test 2
print("\n[MCP Tool 1] check_platform_status('REST API')")
r = check_platform_status("REST API")
print(f"  Degraded       : {[d['component'] for d in r['degraded_components']]}")
print(f"  Hint           : {r['reasoning_hint']}")

# Test 3
print("\n[MCP Tool 2] get_case_history('CASE-703')")
r = get_case_history("CASE-703")
print(f"  Agent attempts        : {r['agent_attempts']}")
print(f"  Escalation recommended: {r['escalation_recommended']}")
print(f"  Hint                  : {r['reasoning_hint']}")

# Test 4
print("\n[MCP Tool 3] escalate_case('CASE-703', ...)")
r = escalate_case(
    case_id="CASE-703",
    reason="3 prior attempts unresolved, SSO authorization root cause suspected",
    findings_summary="Token TOK-402 valid but not SSO-authorized. Org ORG-101 has SSO enabled."
)
print(f"  Escalation ID : {r['escalation_id']}")
print(f"  Assigned to   : {r['assigned_to']}")
print(f"  Hint          : {r['reasoning_hint']}")

print("\n" + "=" * 55)
print("  ALL MCP TOOLS VERIFIED")
print("=" * 55)