"""
Quick agent test — runs 2 scenarios to verify agent works
before running all 8 scenarios.
"""

import sys, json
sys.path.insert(0, '.')

from src.agents.support_agent import run_support_agent

# ── Test Case 1: Billing + features locked (Scenario 2) ──────────────────────
case1 = {
    "case_id": "CASE-702",
    "org_id": "ORG-102",
    "title": "GitHub Actions not running",
    "description": "Our workflows stopped running. We are on Team plan and pay monthly.",
    "feature_name": "github_actions",
}

# ── Test Case 2: PAT failing (Scenario 3) ────────────────────────────────────
case2 = {
    "case_id": "CASE-703",
    "org_id": "ORG-101",
    "title": "PAT failing for org API calls",
    "description": "My personal access token works on personal repos but fails on org resources.",
    "token_id": "TOK-402",
}

def print_result(result: dict):
    print(f"\n  Issue type  : {result.get('issue_type')}")
    print(f"  Decision    : {result.get('decision').upper()}")
    print(f"  Tools used  : {result.get('tools_used')}")
    print(f"  Key findings: {result.get('key_findings', '')[:200]}")
    print(f"\n  Customer response:\n  {result.get('customer_response', '')[:300]}")
    print(f"\n  Internal note:\n  {result.get('internal_note', '')[:200]}")
    print()

print("\nRunning agent test — 2 scenarios...")

print("\n>>> SCENARIO: Billing + Actions locked")
r1 = run_support_agent(case1)
print_result(r1)

print("\n>>> SCENARIO: PAT failing with SSO")
r2 = run_support_agent(case2)
print_result(r2)

print("\nAgent test complete.")