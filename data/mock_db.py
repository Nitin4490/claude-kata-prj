"""
Mock database for GitHub Support Kata.
All 14 business entities as Python dicts.
In a real system this would be a database — here it's in-memory.
"""

# ─── CUSTOMERS ───────────────────────────────────────────────────────────────
CUSTOMERS = {
    "CUST-001": {
        "customer_id": "CUST-001",
        "customer_name": "Acme Corp",
        "region": "us-east",
        "support_tier": "premium",
        "status": "active"
    },
    "CUST-002": {
        "customer_id": "CUST-002",
        "customer_name": "BuildBot Ltd",
        "region": "eu-west",
        "support_tier": "standard",
        "status": "active"
    },
    "CUST-003": {
        "customer_id": "CUST-003",
        "customer_name": "StartupXYZ",
        "region": "ap-south",
        "support_tier": "basic",
        "status": "active"
    },
}

# ─── GITHUB ORGANIZATIONS ────────────────────────────────────────────────────
GITHUB_ORGS = {
    "ORG-101": {
        "org_id": "ORG-101",
        "org_name": "acme-corp",
        "customer_id": "CUST-001",
        "enterprise_id": "ENT-10",
        "current_plan": "GitHub Enterprise Cloud",
        "billing_status": "current",
        "sso_enabled": True
    },
    "ORG-102": {
        "org_id": "ORG-102",
        "org_name": "buildbot-ltd",
        "customer_id": "CUST-002",
        "enterprise_id": None,
        "current_plan": "GitHub Team",
        "billing_status": "past_due",      # <-- billing issue
        "sso_enabled": False
    },
    "ORG-103": {
        "org_id": "ORG-103",
        "org_name": "startupxyz",
        "customer_id": "CUST-003",
        "enterprise_id": None,
        "current_plan": "GitHub Free",
        "billing_status": "current",
        "sso_enabled": False
    },
}

# ─── ENTERPRISE ACCOUNTS ─────────────────────────────────────────────────────
ENTERPRISE_ACCOUNTS = {
    "ENT-10": {
        "enterprise_id": "ENT-10",
        "enterprise_name": "Acme Enterprise",
        "support_tier": "premium",
        "saml_enabled": True,
        "account_status": "active"
    },
}

# ─── SUBSCRIPTIONS ───────────────────────────────────────────────────────────
SUBSCRIPTIONS = {
    "SUB-201": {
        "subscription_id": "SUB-201",
        "scope_type": "org",
        "scope_id": "ORG-101",
        "plan_name": "GitHub Enterprise Cloud",
        "billing_cycle": "annual",
        "renewal_date": "2026-01-01",
        "active_status": True,
        "pending_change": None
    },
    "SUB-202": {
        "subscription_id": "SUB-202",
        "scope_type": "org",
        "scope_id": "ORG-102",
        "plan_name": "GitHub Team",
        "billing_cycle": "monthly",
        "renewal_date": "2026-04-30",
        "active_status": True,
        "pending_change": "downgrade_pending"  # <-- pending downgrade
    },
    "SUB-203": {
        "subscription_id": "SUB-203",
        "scope_type": "org",
        "scope_id": "ORG-103",
        "plan_name": "GitHub Free",
        "billing_cycle": None,
        "renewal_date": None,
        "active_status": True,
        "pending_change": None
    },
}

# ─── INVOICES ────────────────────────────────────────────────────────────────
INVOICES = {
    "INV-301": {
        "invoice_id": "INV-301",
        "customer_id": "CUST-001",
        "billing_period": "2026-03",
        "amount": 21000.00,
        "currency": "USD",
        "payment_status": "paid",
        "due_date": "2026-04-01"
    },
    "INV-302": {
        "invoice_id": "INV-302",
        "customer_id": "CUST-002",
        "billing_period": "2026-03",
        "amount": 400.00,
        "currency": "USD",
        "payment_status": "overdue",   # <-- overdue invoice
        "due_date": "2026-03-31"
    },
}

# ─── ENTITLEMENTS ────────────────────────────────────────────────────────────
ENTITLEMENTS = [
    # Acme Corp (Enterprise) — has advanced security
    {"entitlement_id": "ENT-F-001", "scope_type": "org", "scope_id": "ORG-101",
     "feature_name": "advanced_security", "enabled": True, "source": "enterprise_plan"},
    {"entitlement_id": "ENT-F-002", "scope_type": "org", "scope_id": "ORG-101",
     "feature_name": "code_scanning", "enabled": True, "source": "enterprise_plan"},
    {"entitlement_id": "ENT-F-003", "scope_type": "org", "scope_id": "ORG-101",
     "feature_name": "secret_scanning", "enabled": True, "source": "enterprise_plan"},

    # BuildBot Ltd (Team plan, billing overdue) — actions limited
    {"entitlement_id": "ENT-F-004", "scope_type": "org", "scope_id": "ORG-102",
     "feature_name": "github_actions", "enabled": False, "source": "billing_hold"},  # BLOCKED
    {"entitlement_id": "ENT-F-005", "scope_type": "org", "scope_id": "ORG-102",
     "feature_name": "advanced_security", "enabled": False, "source": "plan_level"},

    # StartupXYZ (Free plan) — no paid features
    {"entitlement_id": "ENT-F-006", "scope_type": "org", "scope_id": "ORG-103",
     "feature_name": "advanced_security", "enabled": False, "source": "plan_level"},
    {"entitlement_id": "ENT-F-007", "scope_type": "org", "scope_id": "ORG-103",
     "feature_name": "github_actions", "enabled": True, "source": "free_plan_limited"},
]

# ─── TOKEN RECORDS ───────────────────────────────────────────────────────────
TOKEN_RECORDS = {
    "TOK-401": {
        "token_id": "TOK-401",
        "token_type": "classic_pat",
        "owner": "dev-alice",
        "org_id": "ORG-101",
        "permissions": ["repo", "read:org", "workflow"],
        "sso_authorized": True,
        "expiration_date": "2027-01-01",
        "revoked": False
    },
    "TOK-402": {
        "token_id": "TOK-402",
        "token_type": "classic_pat",
        "owner": "dev-bob",
        "org_id": "ORG-101",
        "permissions": ["repo"],
        "sso_authorized": False,          # <-- NOT SSO authorized!
        "expiration_date": "2027-06-01",
        "revoked": False
    },
    "TOK-403": {
        "token_id": "TOK-403",
        "token_type": "fine_grained_pat",
        "owner": "dev-carol",
        "org_id": "ORG-102",
        "permissions": ["contents:read"],
        "sso_authorized": False,
        "expiration_date": "2026-03-01",  # <-- EXPIRED
        "revoked": False
    },
    "TOK-404": {
        "token_id": "TOK-404",
        "token_type": "classic_pat",
        "owner": "dev-dave",
        "org_id": "ORG-102",
        "permissions": ["repo", "admin:org"],
        "sso_authorized": False,
        "expiration_date": "2027-12-01",
        "revoked": True                   # <-- REVOKED
    },
}

# ─── SAML CONFIGURATIONS ─────────────────────────────────────────────────────
SAML_CONFIGS = {
    "SAML-501": {
        "saml_config_id": "SAML-501",
        "org_id_or_enterprise_id": "ENT-10",
        "enabled": True,
        "idp_name": "Okta",
        "certificate_expiry": "2026-05-15",   # expiring soon!
        "last_validated": "2026-01-10"
    },
}

# ─── API USAGE ────────────────────────────────────────────────────────────────
API_USAGE = {
    "USG-601": {
        "usage_id": "USG-601",
        "org_id_or_user_id": "ORG-101",
        "api_type": "rest",
        "time_window": "2026-04-09T00:00:00Z",
        "request_count": 4980,
        "throttled_requests": 142          # <-- near rate limit (5000/hr)
    },
    "USG-602": {
        "usage_id": "USG-602",
        "org_id_or_user_id": "ORG-102",
        "api_type": "rest",
        "time_window": "2026-04-09T00:00:00Z",
        "request_count": 1200,
        "throttled_requests": 0
    },
}

# ─── SUPPORT CASES ───────────────────────────────────────────────────────────
SUPPORT_CASES = {
    "CASE-701": {
        "case_id": "CASE-701",
        "customer_id": "CUST-001",
        "org_id": "ORG-101",
        "title": "Advanced security feature not visible",
        "description": "Our org should have advanced security but it's not showing in settings.",
        "severity": "high",
        "status": "open",
        "issue_category": "entitlement"
    },
    "CASE-702": {
        "case_id": "CASE-702",
        "customer_id": "CUST-002",
        "org_id": "ORG-102",
        "title": "GitHub Actions not running",
        "description": "Workflows stopped running, we are on Team plan.",
        "severity": "critical",
        "status": "open",
        "issue_category": "billing_access"
    },
    "CASE-703": {
        "case_id": "CASE-703",
        "customer_id": "CUST-001",
        "org_id": "ORG-101",
        "title": "PAT failing for org API calls",
        "description": "My token works on personal repos but fails on org repos.",
        "severity": "medium",
        "status": "open",
        "issue_category": "authentication"
    },

    # CLARIFY — vague complaint, unknown org
    "CASE-801": {
        "case_id": "CASE-801",
        "customer_id": "CUST-003",
        "org_id": "ORG-UNKNOWN",
        "title": "Something is not working",
        "description": "GitHub is not working for us. Please help.",
        "severity": "medium",
        "status": "open",
        "issue_category": "unknown"
    },

    # ESCALATE — 4 prior failed attempts, SAML enterprise issue
    "CASE-802": {
        "case_id": "CASE-802",
        "customer_id": "CUST-001",
        "org_id": "ORG-101",
        "title": "SAML SSO repeatedly failing — 4th escalation",
        "description": (
            "SAML SSO login has been failing for 3 weeks. "
            "We have contacted support 4 times. Each time we are told "
            "to reconfigure Okta but the issue persists. "
            "Our SAML certificate was recently renewed by our IdP admin."
        ),
        "severity": "critical",
        "status": "open",
        "issue_category": "saml"
    },
}

# ─── CASE HISTORY ────────────────────────────────────────────────────────────
CASE_HISTORY = [
    {"event_id": "EVT-801", "case_id": "CASE-703", "event_type": "created",
     "actor": "dev-bob", "timestamp": "2026-04-01T09:00:00Z",
     "notes": "First report of token failure"},
    {"event_id": "EVT-802", "case_id": "CASE-703", "event_type": "agent_response",
     "actor": "support-bot", "timestamp": "2026-04-02T11:00:00Z",
     "notes": "Suggested regenerating token. Issue persisted."},
    {"event_id": "EVT-803", "case_id": "CASE-703", "event_type": "agent_response",
     "actor": "support-bot", "timestamp": "2026-04-05T14:00:00Z",
     "notes": "Checked permissions — seemed correct. Issue still open."},
    {"event_id": "EVT-804", "case_id": "CASE-703", "event_type": "customer_reply",
     "actor": "dev-bob", "timestamp": "2026-04-08T10:00:00Z",
     "notes": "Still failing. Multiple regeneration attempts failed."},

    # CASE-802: 4 prior failed attempts → forces escalation
    {"event_id": "EVT-901", "case_id": "CASE-802", "event_type": "created",
     "actor": "admin-alice", "timestamp": "2026-03-18T09:00:00Z",
     "notes": "First SAML failure report after Okta certificate renewal"},
    {"event_id": "EVT-902", "case_id": "CASE-802", "event_type": "agent_response",
     "actor": "support-bot", "timestamp": "2026-03-19T11:00:00Z",
     "notes": "Suggested re-uploading SAML certificate in GitHub org settings. Issue persisted."},
    {"event_id": "EVT-903", "case_id": "CASE-802", "event_type": "agent_response",
     "actor": "support-bot", "timestamp": "2026-03-25T14:00:00Z",
     "notes": "Checked SSO enforcement settings. Appeared correct. Issue unresolved."},
    {"event_id": "EVT-904", "case_id": "CASE-802", "event_type": "agent_response",
     "actor": "support-bot", "timestamp": "2026-04-01T10:00:00Z",
     "notes": "Verified IdP metadata URL. No fix. Customer frustrated."},
    {"event_id": "EVT-905", "case_id": "CASE-802", "event_type": "agent_response",
     "actor": "support-bot", "timestamp": "2026-04-07T16:00:00Z",
     "notes": "4th attempt. Suggested disabling and re-enabling SSO. Still failing."},
    {"event_id": "EVT-906", "case_id": "CASE-802", "event_type": "customer_reply",
     "actor": "admin-alice", "timestamp": "2026-04-08T09:00:00Z",
     "notes": "Extremely frustrated. 4 support contacts, no resolution. Threatening churn."},
]

# ─── SERVICE STATUS ───────────────────────────────────────────────────────────
SERVICE_STATUS = [
    {"service_status_id": "SVC-901", "component": "GitHub Actions",
     "region": "global", "status": "operational", "incident_id": None,
     "updated_at": "2026-04-09T06:00:00Z"},
    {"service_status_id": "SVC-902", "component": "REST API",
     "region": "us-east", "status": "degraded", "incident_id": "INC-001",
     "updated_at": "2026-04-09T07:30:00Z"},
    {"service_status_id": "SVC-903", "component": "GitHub Pages",
     "region": "global", "status": "operational", "incident_id": None,
     "updated_at": "2026-04-09T06:00:00Z"},
]

# ─── INCIDENTS ────────────────────────────────────────────────────────────────
INCIDENTS = {
    "INC-001": {
        "incident_id": "INC-001",
        "title": "REST API elevated error rates in us-east",
        "severity": "minor",
        "affected_services": ["REST API"],
        "start_time": "2026-04-09T07:15:00Z",
        "end_time": None,              # still ongoing
        "status": "investigating"
    },
}


# ─── HELPER LOOKUP FUNCTIONS ─────────────────────────────────────────────────
def get_org_by_name(name: str) -> dict | None:
    for org in GITHUB_ORGS.values():
        if org["org_name"].lower() == name.lower():
            return org
    return None

def get_entitlements_for_org(org_id: str) -> list:
    return [e for e in ENTITLEMENTS if e["scope_id"] == org_id]

def get_tokens_for_org(org_id: str) -> list:
    return [t for t in TOKEN_RECORDS.values() if t["org_id"] == org_id]

def get_case_history_for_case(case_id: str) -> list:
    return [e for e in CASE_HISTORY if e["case_id"] == case_id]

def get_service_status_all() -> list:
    return SERVICE_STATUS

def get_active_incidents() -> list:
    return [i for i in INCIDENTS.values() if i["status"] != "resolved"]
