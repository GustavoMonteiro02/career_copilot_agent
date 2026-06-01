from pydantic import BaseModel, Field


class AuthStatusResponse(BaseModel):
    auth_enabled: bool
    authenticated: bool
    user_id: str | None = None
    actor: str | None = None
    role: str | None = None
    token_label: str | None = None
    username: str | None = None
    email: str | None = None
    display_name: str | None = None


class SignupRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    display_name: str | None = Field(default=None, max_length=100)


class SignupResponse(BaseModel):
    created: bool
    requires_login: bool = True
    user_id: str
    username: str
    email: str
    display_name: str
    role: str


class LoginRequest(BaseModel):
    identifier: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class LoginResponse(BaseModel):
    authenticated: bool
    user_id: str
    actor: str
    role: str
    token_label: str | None = None
    username: str | None = None
    email: str | None = None
    display_name: str | None = None


class LogoutResponse(BaseModel):
    logged_out: bool
