from ninja_extra import NinjaExtraAPI
from ninja_jwt.controller import NinjaJWTDefaultController
from users.api import router as auth_router


api = NinjaExtraAPI()  # django-ninja-jwt
api.register_controllers(NinjaJWTDefaultController)

api.add_router("/auth", auth_router)
