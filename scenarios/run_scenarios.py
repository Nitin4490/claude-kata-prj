"""
Run all 8 required kata scenarios.
Saves each output to outputs/scenario_N_output.json
Also prints a clean summary table.

Run:
    python scenarios/run_scenarios.py
"""

import os
import sys
import json
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.agents.support_agent import run_support_agent

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'outputs')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── All 8 Required Scenarios ──────────────────────────────────────────────────

SCENARIOS = [

    # Scenario 1: Feature entitlement dispute
    {
        "scenario_num": 1,
        "scenario_name": "Feature entitlement dispute",
        "case": {
            "case_id": "CASE-701",
            "org_id": "ORG-101",
            "title": "Advanced security feature not visible in org settings",
            "description": (
                "Our organization should have access to GitHub Advanced Security "
                "as part of our Enterprise plan, but the feature does not appear "
                "in our organization settings. We are paying for Enterprise Cloud."
            ),
            "feature_name": "advanced_security",
        }
    },

    # Scenario 2: Paid features locked
    {
        "scenario_num": 2,
        "scenario_name": "Paid features locked",
        "case": {
            "case_id": "CASE-702",
            "org_id": "ORG-102",
            "title": "GitHub Actions workflows not running on Team plan",
            "description": (
                "Our GitHub Actions workflows have stopped running completely. "
                "We are on the Team plan and pay monthly. This is blocking "
                "our CI/CD pipeline and all deployments."
            ),
            "feature_name": "github_actions",
        }
    },

    # Scenario 3: PAT failing for org resources
    {
        "scenario_num": 3,
        "scenario_name": "PAT failing for org resources",
        "case": {
            "case_id": "CASE-703",
            "org_id": "ORG-101",
            "title": "Personal access token fails on organization API calls",
            "description": (
                "My personal access token works fine on personal repositories "
                "but returns 401 Unauthorized when accessing organization "
                "resources via the REST API. Token has repo and read:org scopes."
            ),
            "token_id": "TOK-402",
        }
    },

    # Scenario 4: REST API rate limit complaint
    {
        "scenario_num": 4,
        "scenario_name": "REST API rate limit complaint",
        "case": {
            "case_id": "CASE-704",
            "org_id": "ORG-101",
            "title": "REST API returning errors — is GitHub down?",
            "description": (
                "We are getting HTTP 429 and 403 errors from the GitHub REST API. "
                "Our automation scripts are failing. We think GitHub might be "
                "having an outage. This started about an hour ago."
            ),
        }
    },

    # Scenario 5: SAML SSO login failure
    {
        "scenario_num": 5,
        "scenario_name": "SAML SSO login failure",
        "case": {
            "case_id": "CASE-705",
            "org_id": "ORG-101",
            "title": "Users cannot authenticate through SAML SSO",
            "description": (
                "Multiple users in our organization are unable to log in "
                "through SAML SSO. They get an authentication error after "
                "being redirected from our Okta identity provider. "
                "This started affecting users today."
            ),
        }
    },

    # Scenario 6: Repeated unresolved authentication issue
    {
        "scenario_num": 6,
        "scenario_name": "Repeated unresolved authentication issue",
        "case": {
            "case_id": "CASE-703",
            "org_id": "ORG-101",
            "title": "PAT authentication issue — multiple prior attempts unresolved",
            "description": (
                "This is a follow-up on an ongoing token authentication issue. "
                "We have contacted support multiple times. The token keeps failing "
                "for organization resources despite regenerating it twice. "
                "Previous support responses have not resolved the issue."
            ),
            "token_id": "TOK-402",
        }
    },

    # Scenario 7: Ambiguous complaint
    {
        "scenario_num": 7,
        "scenario_name": "Ambiguous complaint",
        "case": {
            "case_id": "CASE-706",
            "org_id": "ORG-102",
            "title": "GitHub is broken for our org",
            "description": (
                "GitHub is broken for our organization. Nothing is working. "
                "Please fix it urgently."
            ),
        }
    },

    # Scenario 8: Billing plus technical issue
    {
        "scenario_num": 8,
        "scenario_name": "Billing plus technical issue",
        "case": {
            "case_id": "CASE-702",
            "org_id": "ORG-102",
            "title": "Billing issue causing API and Actions failures",
            "description": (
                "We have a billing problem and now our GitHub Actions are not "
                "running and our API automation scripts are also failing with "
                "403 errors. We think the billing issue may have caused loss "
                "of access to features we depend on for our deployments."
            ),
            "feature_name": "github_actions",
        }
    },

    # Scenario 9: CLARIFY — vague complaint, no actionable detail
    {
        "scenario_num": 9,
        "scenario_name": "Ambiguous — needs clarification",
        "case": {
            "case_id": "CASE-801",
            "org_id": "ORG-UNKNOWN",
            "title": "Something is not working",
            "description": (
                "GitHub is not working for us. Please help urgently."
            ),
        }
    },

    # Scenario 10: ESCALATE — 4 prior failed attempts, SAML enterprise
    {
        "scenario_num": 10,
        "scenario_name": "Repeated SAML failure — escalate",
        "case": {
            "case_id": "CASE-802",
            "org_id": "ORG-101",
            "title": "SAML SSO repeatedly failing — 4th escalation",
            "description": (
                "SAML SSO login has been failing for 3 weeks. "
                "We have contacted support 4 times with no resolution. "
                "Our SAML certificate was recently renewed by our Okta admin "
                "but users still cannot authenticate."
            ),
        }
    },
]


# ── Run one scenario ──────────────────────────────────────────────────────────

def run_scenario(s: dict) -> dict:
    num  = s["scenario_num"]
    name = s["scenario_name"]
    case = s["case"]

    print(f"\n{'─'*60}")
    print(f"Scenario {num}: {name}")
    print(f"{'─'*60}")

    start = time.time()
    result = run_support_agent(case)
    elapsed = round(time.time() - start, 1)

    output = {
        "scenario_num":  num,
        "scenario_name": name,
        "case_input":    case,
        "result":        result,
        "elapsed_sec":   elapsed,
    }

    # Save to outputs/
    fname = os.path.join(OUTPUT_DIR, f"scenario_{num:02d}_output.json")
    with open(fname, "w") as f:
        json.dump(output, f, indent=2, default=str)

    print(f"  Saved → {fname}")
    print(f"  Decision : {result.get('decision', '?').upper()}")
    print(f"  Issue    : {result.get('issue_type', '?')}")
    print(f"  Time     : {elapsed}s")

    return output


# ── Summary printer ───────────────────────────────────────────────────────────

def print_summary(results: list):
    print(f"\n{'='*60}")
    print(f"  FINAL SUMMARY — {len(results)} Scenarios")
    print(f"{'='*60}")
    print(f"  {'#':<4} {'Scenario':<38} {'Decision':<10} {'Time'}")
    print(f"  {'─'*56}")
    for r in results:
        num      = r["scenario_num"]
        name     = r["scenario_name"][:37]
        decision = r["result"].get("decision", "?").upper()
        elapsed  = r["elapsed_sec"]
        marker   = "✓" if decision == "RESOLVE" else ("?" if decision == "CLARIFY" else "↑")
        print(f"  {num:<4} {name:<38} {marker} {decision:<9} {elapsed}s")

    decisions = [r["result"].get("decision") for r in results]
    print(f"\n  Resolved  : {decisions.count('resolve')}")
    print(f"  Clarify   : {decisions.count('clarify')}")
    print(f"  Escalated : {decisions.count('escalate')}")
    print(f"{'='*60}")
    print(f"\n  All outputs saved to: outputs/")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  GitHub Support Kata — Running All 10 Scenarios")
    print("=" * 60)

    all_results = []
    for scenario in SCENARIOS:
        result = run_scenario(scenario)
        all_results.append(result)
        time.sleep(1)   # avoid API rate limits

    print_summary(all_results)

    # Save combined summary
    summary_path = os.path.join(OUTPUT_DIR, "all_scenarios_summary.json")
    with open(summary_path, "w") as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"\n  Combined summary → {summary_path}")
