class Token:
    def __init__(self, token_id, valid, sso_authorized, permissions):
        self.token_id = token_id
        self.valid = valid
        self.sso_authorized = sso_authorized
        self.permissions = permissions


TOKEN_DB = {
    "token_1": Token(
        token_id="token_1",
        valid=True,
        sso_authorized=False,
        permissions=["repo"]
    )
}