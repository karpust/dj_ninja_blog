from django.contrib.auth.models import User
from ninja import Router
from ninja.errors import HttpError
from django.contrib.auth.hashers import make_password
from users.schemas import UserRegisterSchema, UserOutSchema

router = Router(tags=["auth"])

@router.post("/register/", response=UserOutSchema)
def register(request, data: UserRegisterSchema):
    if User.objects.filter(username=data.username).exists():
        raise HttpError(400, "Username already taken")
    user = User.objects.create(
        username=data.username,
        password=make_password(data.password),
    )
    return UserOutSchema.model_validate(user)