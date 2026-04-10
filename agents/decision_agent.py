from utils.logger import logger


class DecisionAgent:
    def run(self, case, rag_data, tool_data):
        text = case["text"].lower()

        subscription = tool_data.get("subscription", {})
        token = tool_data.get("token", {})
        saml = tool_data.get("saml", {})

        documents = rag_data.get("documents", [])

        findings = []
        evidence_used = []
        decision = "clarify"
        reason = ""
        confidence = "low"
        issue_type = "unknown"

        # 🔥 SAML
        if "saml" in text or "sso" in text:
            issue_type = "saml"

            if not saml.get("valid_config"):
                decision = "escalate"
                reason = "SAML configuration is invalid and requires admin intervention"
                confidence = "high"

                findings.append("Invalid SAML configuration")

                # ✅ Link evidence
                evidence_used = [
                    doc for doc in documents if "saml" in doc.lower()
                ]

        # 🔥 TOKEN
        elif "token" in text:
            issue_type = "authentication"

            if not token.get("sso_authorized"):
                decision = "resolve"
                reason = "Token requires SSO authorization"
                confidence = "high"

                findings.append("SSO not authorized")

                evidence_used = [
                    doc for doc in documents if "token" in doc.lower()
                ]

        # 🔥 BILLING
        elif "billing" in text:
            issue_type = "billing"

            if subscription.get("billing_status") != "active":
                decision = "resolve"
                reason = "Billing inactive causing feature lock"
                confidence = "high"

                findings.append("Billing inactive")

                evidence_used = [
                    doc for doc in documents if "billing" in doc.lower()
                ]

        logger.info(f"[DecisionAgent] {decision} | {issue_type} | {reason}")

        return {
            "type": "decision",
            "issue_type": issue_type,
            "decision": decision,
            "reason": reason,
            "confidence": confidence,
            "findings": findings,
            "evidence_used": evidence_used  # ✅ NEW FIELD
        }