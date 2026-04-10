class Organization:
    def __init__(self, org_id, name, plan, billing_status, sso_enabled):
        self.org_id = org_id
        self.name = name
        self.plan = plan
        self.billing_status = billing_status
        self.sso_enabled = sso_enabled


# Mock DB (for now)
ORG_DB = {
    "org_1": Organization(
        org_id="org_1",
        name="TestOrg",
        plan="free",
        billing_status="inactive",
        sso_enabled=True
    )
}