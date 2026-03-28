from pydantic import BaseModel


class AuthCallbackRequest(BaseModel):
    provider: str
    code: str
    code_verifier: str | None = None
    redirect_uri: str


class AuthResponse(BaseModel):
    token: str
    refresh_token: str | None = None
    user: dict


class RefreshRequest(BaseModel):
    refresh_token: str
