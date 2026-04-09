"""
Tool functions for GitHub Support Resolution System.
Each function represents a capability the agent can call.
Returns structured dicts with a 'reasoning_hint' key.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from data.mock_db import (
    CUSTOMERS, GITHUB_ORGS, ENTERPRISE_ACCOUNTS,
    SUBSCRIPTIONS, INVOICES, ENTITLEMENTS,
    TOKEN_RECORDS, SAML_CONFIGS, API_USAGE,
    SUPPORT_CASES, CASE_HISTORY, SERVICE_STATUS, INCIDENTS,
    get_entitlements_for_org, get_tokens_for_org,
    get_case_history_for_case, get_active_incidents
)


# ─── TOOL 1: Get Org Context ─────────────────────────────────────────────────

def get_org_context(org_id: str) -> dict:
    """
    Returns merged context: org + customer + enterprise (if any).
    First thing orchestrator calls to understand who the customer is.
    """
    org = GITHUB_ORGS.get(org_id)
    if not org:
        return {"error": f"Org '{org_id}' not found", "reasoning_hint": "Unknown org — ask customer for correct org name."}

    customer = CUSTOMERS.get(org["customer_id"], {})
    enterprise = ENTERPRISE_ACCOUNTS.get(org.get("enterprise_id")) if org.get("enterprise_id") else None

    # Find subscription for this org
    subscription = next(
        (s for s in SUBSCRIPTIONS.values() if s["scope_id"] == org_id), None
    )

    hint = (
        f"Org is on '{org['current_plan']}' with billing status '{org['billing_status']}'. "
        + (f"Has pending change: {subscription['pending_change']}." if subscription and subscription.get("pending_change") else "")
        + (" SSO is enabled — token issues may be SSO-related." if org["sso_enabled"] else " SSO is NOT enabled.")
    )

    return {
        "org": org,
        "customer": customer,
        "enterprise": enterprise,
        "subscription": subscription,
        "reasoning_hint": hint
    }


# ─── TOOL 2: Check Plan and Billing ──────────────────────────────────────────

def check_plan_and_billing(org_id: str) -> dict:
    """
    Returns subscription details + latest invoice status.
    Use when customer complains about features being locked or billing issues.
    """
    subscription = next(
        (s for s in SUBSCRIPTIONS.values() if s["scope_id"] == org_id), None
    )
    org = GITHUB_ORGS.get(org_id, {})
    customer_id = org.get("customer_id")

    invoices = [
        inv for inv in INVOICES.values()
        if inv["customer_id"] == customer_id
    ] if customer_id else []

    overdue_invoices = [inv for inv in invoices if inv["payment_status"] == "overdue"]
    billing_status = org.get("billing_status", "unknown")

    if billing_status == "past_due" or overdue_invoices:
        hint = (
            "Billing is overdue — this is likely why paid features are locked. "
            "Customer needs to settle payment to restore access."
        )
    elif subscription and subscription.get("pending_change"):
        hint = f"Plan change pending: '{subscription['pending_change']}'. Features may be transitioning."
    elif subscription and subscription.get("active_status"):
        hint = f"Subscription is active on '{subscription['plan_name']}'. Billing looks healthy."
    else:
        hint = "No active subscription found — org may be on free tier."

    return {
        "subscription": subscription,
        "billing_status": billing_status,
        "invoices": invoices,
        "overdue_invoices": overdue_invoices,
        "reasoning_hint": hint
    }


# ─── TOOL 3: Check Feature Entitlement ───────────────────────────────────────

def check_entitlement(org_id: str, feature_name: str) -> dict:
    """
    Checks if a specific feature is enabled for an org, and why/why not.
    Use for entitlement disputes and 'why can't I use feature X' cases.
    """
    all_entitlements = get_entitlements_for_org(org_id)
    match = next(
        (e for e in all_entitlements if e["feature_name"] == feature_name), None
    )

    org = GITHUB_ORGS.get(org_id, {})

    if not match:
        hint = (
            f"No entitlement record for '{feature_name}' on org '{org_id}'. "
            "This feature may not exist on their plan — check plan documentation."
        )
        return {
            "feature_name": feature_name,
            "org_id": org_id,
            "enabled": False,
            "source": "no_record",
            "all_entitlements": all_entitlements,
            "reasoning_hint": hint
        }

    if match["enabled"]:
        hint = f"Feature '{feature_name}' IS enabled. Source: {match['source']}. If user can't see it, may be a UI/cache issue."
    elif match["source"] == "billing_hold":
        hint = f"Feature '{feature_name}' is BLOCKED due to billing hold. Resolve billing first."
    elif match["source"] == "plan_level":
        hint = f"Feature '{feature_name}' is NOT available on plan '{org.get('current_plan')}'. Customer needs to upgrade."
    else:
        hint = f"Feature '{feature_name}' is disabled. Reason: {match['source']}."

    return {
        "feature_name": feature_name,
        "org_id": org_id,
        "enabled": match["enabled"],
        "source": match["source"],
        "all_entitlements": all_entitlements,
        "reasoning_hint": hint
    }


# ─── TOOL 4: Check Token Status ──────────────────────────────────────────────

def check_token_status(token_id: str) -> dict:
    """
    Returns full token health: expired? revoked? SSO authorized?
    Use when developer reports PAT failing or authentication errors.
    """
    from datetime import datetime, timezone

    token = TOKEN_RECORDS.get(token_id)
    if not token:
        return {
            "error": f"Token '{token_id}' not found",
            "reasoning_hint": "Token not in system — may be a different token or wrong ID provided."
        }

    now = datetime.now(timezone.utc)
    expiry_str = token["expiration_date"].replace("Z", "")
    expiry = datetime.fromisoformat(expiry_str).replace(tzinfo=timezone.utc)
    is_expired = now > expiry

    org = GITHUB_ORGS.get(token["org_id"], {})
    sso_required = org.get("sso_enabled", False)

    # Determine primary problem
    if token["revoked"]:
        hint = "Token is REVOKED. A new token must be created — no other fix possible."
    elif is_expired:
        hint = f"Token EXPIRED on {token['expiration_date']}. Customer must generate a new token."
    elif sso_required and not token["sso_authorized"]:
        hint = (
            "Token is valid but NOT authorized for SSO. "
            "Customer must go to org settings and authorize the token for SAML SSO."
        )
    elif not all(p in token["permissions"] for p in ["repo"]):
        hint = "Token may be missing required permissions. Review 'permissions' list."
    else:
        hint = "Token appears healthy — check org-level PAT policy or IP restrictions."

    return {
        "token_id": token_id,
        "token_type": token["token_type"],
        "owner": token["owner"],
        "org_id": token["org_id"],
        "permissions": token["permissions"],
        "sso_authorized": token["sso_authorized"],
        "sso_required_by_org": sso_required,
        "is_expired": is_expired,
        "is_revoked": token["revoked"],
        "expiration_date": token["expiration_date"],
        "reasoning_hint": hint
    }


# ─── TOOL 5: Get Case History ─────────────────────────────────────────────────

def get_prior_case_history(case_id: str) -> dict:
    """
    Returns all prior events for a case.
    Use to detect repeated unresolved issues that need escalation.
    """
    events = get_case_history_for_case(case_id)
    case = SUPPORT_CASES.get(case_id, {})

    agent_attempts = [e for e in events if e["event_type"] == "agent_response"]
    customer_replies = [e for e in events if e["event_type"] == "customer_reply"]
    unresolved_attempts = len(agent_attempts)

    if unresolved_attempts >= 3:
        hint = (
            f"ESCALATION SIGNAL: {unresolved_attempts} prior agent attempts, all unresolved. "
            "Pattern suggests this needs human expert review."
        )
    elif unresolved_attempts >= 2:
        hint = f"{unresolved_attempts} prior attempts without resolution. Consider escalating if next attempt also fails."
    elif unresolved_attempts == 1:
        hint = "One prior attempt. Still early — try standard resolution steps."
    else:
        hint = "No prior attempts. Fresh case — start with standard diagnostics."

    return {
        "case_id": case_id,
        "case_title": case.get("title", "Unknown"),
        "total_events": len(events),
        "agent_attempts": unresolved_attempts,
        "customer_replies": len(customer_replies),
        "events": events,
        "escalation_recommended": unresolved_attempts >= 3,
        "reasoning_hint": hint
    }


# ─── TOOL 6: Check Service and Incident Status ───────────────────────────────

def check_service_status(component: str = None) -> dict:
    """
    Returns current GitHub service health and active incidents.
    Use first when customer says 'GitHub is broken' to rule out platform issues.
    """
    statuses = SERVICE_STATUS
    if component:
        statuses = [s for s in SERVICE_STATUS if component.lower() in s["component"].lower()]

    active_incidents = get_active_incidents()
    degraded = [s for s in statuses if s["status"] != "operational"]

    if degraded or active_incidents:
        hint = (
            f"Platform issue detected: {len(degraded)} degraded component(s), "
            f"{len(active_incidents)} active incident(s). "
            "Customer issue may be caused by platform-side problem — not account-specific."
        )
    else:
        hint = "All services operational. Issue is likely account-specific, not a platform outage."

    return {
        "component_filter": component,
        "statuses": statuses,
        "degraded_components": degraded,
        "active_incidents": active_incidents,
        "platform_issue_detected": bool(degraded or active_incidents),
        "reasoning_hint": hint
    }


# ─── TOOL 7: Create Escalation Artifact ──────────────────────────────────────

def create_escalation(case_id: str, reason: str, findings: dict) -> dict:
    """
    Creates an escalation record when the case needs human expert review.
    Use when: repeated failures, billing anomalies, SAML enterprise issues.
    """
    import datetime

    case = SUPPORT_CASES.get(case_id, {})

    escalation = {
        "escalation_id": f"ESC-{case_id}-{datetime.datetime.now().strftime('%Y%m%d%H%M')}",
        "case_id": case_id,
        "case_title": case.get("title", "Unknown"),
        "customer_id": case.get("customer_id"),
        "org_id": case.get("org_id"),
        "severity": case.get("severity", "medium"),
        "escalation_reason": reason,
        "key_findings": findings,
        "escalated_at": datetime.datetime.now().isoformat(),
        "status": "escalated",
        "assigned_to": "tier2-support-queue",
        "reasoning_hint": (
            f"Escalation created because: {reason}. "
            "This case has been queued for human expert review."
        )
    }

    return escalation


# ─── TOOL REGISTRY (for agent to reference) ──────────────────────────────────

TOOL_REGISTRY = {
    "get_org_context": {
        "function": get_org_context,
        "description": "Get org + customer + enterprise + subscription context",
        "params": {"org_id": "string — the GitHub org ID e.g. ORG-101"}
    },
    "check_plan_and_billing": {
        "function": check_plan_and_billing,
        "description": "Check subscription plan and invoice/billing status",
        "params": {"org_id": "string — the GitHub org ID"}
    },
    "check_entitlement": {
        "function": check_entitlement,
        "description": "Check if a feature is enabled for an org and why",
        "params": {
            "org_id": "string — the GitHub org ID",
            "feature_name": "string — e.g. 'advanced_security', 'github_actions'"
        }
    },
    "check_token_status": {
        "function": check_token_status,
        "description": "Check PAT health — expired, revoked, SSO authorized",
        "params": {"token_id": "string — the token ID e.g. TOK-401"}
    },
    "get_prior_case_history": {
        "function": get_prior_case_history,
        "description": "Get prior support events for a case — detect repeated failures",
        "params": {"case_id": "string — the case ID e.g. CASE-703"}
    },
    "check_service_status": {
        "function": check_service_status,
        "description": "Check GitHub platform health and active incidents",
        "params": {"component": "string (optional) — e.g. 'REST API', 'GitHub Actions'"}
    },
    "create_escalation": {
        "function": create_escalation,
        "description": "Create an escalation artifact for human review",
        "params": {
            "case_id": "string — the case ID",
            "reason": "string — why escalating",
            "findings": "dict — key findings from investigation"
        }
    },
}
