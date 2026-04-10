from entities.organization import ORG_DB

def check_subscription(org_id):
    org = ORG_DB.get(org_id)

    if not org:
        return {"error": "Organization not found"}

    return {
        "org_id": org.org_id,
        "plan": org.plan,
        "billing_status": org.billing_status
    }