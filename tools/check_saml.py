from entities.saml import SAML_DB

def check_saml(org_id):
    saml = SAML_DB.get(org_id)

    if not saml:
        return {"error": "No SAML config"}

    return {
        "enabled": saml.enabled,
        "valid_config": saml.valid_config
    }