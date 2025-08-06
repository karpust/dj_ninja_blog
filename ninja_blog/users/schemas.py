from ninja import Schema
from pydantic import constr, ConfigDict


class UserRegisterSchema(Schema):
    username: constr(min_length=3, max_length=50)
    password: constr(min_length=6)


class UserOutSchema(Schema):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)


class LoginIn(Schema):
    username: str
    password: str


class TokenOut(Schema):
    access: str
    refresh: str


class LogoutIn(Schema):
    refresh: str
