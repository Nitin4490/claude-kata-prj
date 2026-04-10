class ResponseAgent:
    def run(self, case, decision_data, rag_data, tool_data):
        decision = decision_data["decision"]
        reason = decision_data["reason"]
        findings = decision_data["findings"]
        issue_type = decision_data.get("issue_type", "unknown")

        text = case["text"].lower()

        # 🧑‍💻 Customer Response (SMART + ACTIONABLE)

        # ✅ RESOLVE
        if decision == "resolve":

            # 🔹 Token issue
            if issue_type == "authentication":
                customer_response = f"""
Hello,

We identified that your personal access token is not properly authorized.

Reason:
{reason}

To fix this:
1. Go to GitHub → Settings → Developer Settings → Personal Access Tokens
2. Re-authorize the token for your organization
3. Ensure required permissions (e.g., repo access) are granted

This should resolve your issue.

Best regards,
GitHub Support
"""

            # 🔹 Billing / plan issue
            elif issue_type == "billing":
                customer_response = f"""
Hello,

We found that your billing status is affecting access to paid features.

Reason:
{reason}

To resolve this:
1. Check your billing status in GitHub Billing settings
2. Ensure your subscription is active
3. Complete any pending payments

Once billing is active, your access should be restored.

Best regards,
GitHub Support
"""

            # 🔹 Feature entitlement
            elif issue_type == "entitlement":
                customer_response = f"""
Hello,

The feature you are trying to access is not available on your current plan.

Reason:
{reason}

To access this feature:
1. Review available GitHub plans
2. Upgrade your plan if needed

Let us know if you need help with upgrading.

Best regards,
GitHub Support
"""

            # 🔹 API issue
            elif issue_type == "api":
                customer_response = f"""
Hello,

Your issue appears to be related to API usage limits.

Reason:
{reason}

To resolve this:
1. Check your current API rate limit
2. Reduce request frequency or implement retries
3. Use authenticated requests for higher limits

This should help stabilize your API usage.

Best regards,
GitHub Support
"""

            # 🔹 Default resolve
            else:
                customer_response = f"""
Hello,

We have identified the issue:

{reason}

Please follow the recommended steps and let us know if the issue persists.

Best regards,
GitHub Support
"""

        # ⚠️ CLARIFY
        elif decision == "clarify":
            customer_response = f"""
Hello,

We need more information to assist you effectively.

Please provide:
- Exact error message
- Steps to reproduce the issue
- Relevant screenshots (if possible)

This will help us diagnose the issue faster.

Best regards,
GitHub Support
"""

        # 🚨 ESCALATE
        else:
            if issue_type == "saml":
                customer_response = f"""
Hello,

Your issue appears to be related to SAML SSO configuration.

Reason:
{reason}

This typically requires administrator-level changes or deeper investigation.

We have escalated your case to our specialized team and will update you shortly.

Best regards,
GitHub Support
"""
            else:
                customer_response = f"""
Hello,

Your issue requires further investigation from our specialized team.

Reason:
{reason}

We have escalated your case and will update you shortly.

Best regards,
GitHub Support
"""

        # 🧾 Internal Note (enhanced)

        internal_note = f"""
Decision: {decision}
Issue Type: {issue_type}
Reason: {reason}
Confidence: {decision_data.get("confidence")}

Findings:
{findings}

Tool Data:
{tool_data}

RAG Evidence:
{rag_data}
"""

        return {
            "type": "response",
            "customer_response": customer_response.strip(),
            "internal_note": internal_note.strip()
        }