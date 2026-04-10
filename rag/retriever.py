def retrieve(query, k=3):
    query = query.lower()

    # 🔥 Smart keyword-based retrieval (offline RAG)

    if "saml" in query or "sso" in query:
        return [
            "SAML SSO requires proper IdP configuration.",
            "Users must be correctly mapped in identity provider.",
            "SAML failures often occur due to invalid certificates or config."
        ]

    elif "token" in query:
        return [
            "Personal access tokens must have correct permissions.",
            "Tokens must be authorized for SAML SSO if org enforces it.",
            "Expired or revoked tokens will fail authentication."
        ]

    elif "billing" in query or "plan" in query:
        return [
            "Billing issues can restrict access to paid features.",
            "Inactive subscription can disable premium functionality.",
            "Plan upgrades may take time to reflect."
        ]

    elif "api" in query:
        return [
            "GitHub REST API has rate limits.",
            "Unauthenticated requests have lower limits.",
            "Exceeding rate limit results in request failures."
        ]

    else:
        return [
            "GitHub issues may require more context.",
            "Check documentation or logs for details.",
            "Provide more information for accurate diagnosis."
        ]