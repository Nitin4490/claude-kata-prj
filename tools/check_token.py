from entities.token import TOKEN_DB

def check_token(token_id):
    token = TOKEN_DB.get(token_id)

    if not token:
        return {"error": "Token not found"}

    return {
        "valid": token.valid,
        "sso_authorized": token.sso_authorized,
        "permissions": token.permissions
    }