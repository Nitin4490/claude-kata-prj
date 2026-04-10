class SAMLConfig:
    def __init__(self, enabled, valid_config):
        self.enabled = enabled
        self.valid_config = valid_config


SAML_DB = {
    "org_1": SAMLConfig(
        enabled=True,
        valid_config=False
    )
}