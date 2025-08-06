import logging

from django.contrib.auth.models import User
from ninja import Router
from ninja.errors import HttpError
from django.contrib.auth.hashers import make_password
from ninja_jwt.tokens import RefreshToken

from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils.timezone import now
from ninja.responses import Response

from users.schemas import UserRegisterSchema, UserOutSchema, TokenOut, LoginIn, LogoutIn

router = Router(tags=["auth"])

logger = logging.getLogger("users")


@router.post("/register/", response=UserOutSchema)
def register(request, data: UserRegisterSchema):
    if User.objects.filter(username=data.username).exists():
        logger.warning(f"[REGISTER] Attempt to register with taken username: '{data.username}'")
        raise HttpError(400, "Username already taken")
    user = User.objects.create(
        username=data.username,
        password=make_password(data.password),
    )
    logger.info(f"[REGISTER] New user registered: '{user.username}' (ID={user.id})")
    return UserOutSchema.model_validate(user)


@router.post("/login/", response={200: TokenOut, 401: dict})
def login(request, data: LoginIn):
    user = authenticate(username=data.username, password=data.password)
    if user is not None:
        refresh = RefreshToken.for_user(user)

        logger.info(f"[LOGIN] User '{user.username}' logged in at {now()}")

        return TokenOut(
            access=str(refresh.access_token),
            refresh=str(refresh),
        )
    return Response({"detail": "Invalid username or password"}, status=401)


@router.post("/logout/", auth=None)
def logout(request, data: LogoutIn):
    try:
        token = RefreshToken(data.refresh)
        user_id = token["user_id"]
        token.blacklist()

        logger.info(f"[LOGOUT] User ID '{user_id}' logged out at {now()}")

        return {"detail": "Successfully logged out"}
    except Exception:
        return Response({"detail": "Invalid or expired token"}, status=400)
