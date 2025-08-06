from ninja_extra import NinjaExtraAPI
from ninja_jwt.controller import NinjaJWTDefaultController
from users.api import router as auth_router
from articles.api import router as article_router
from comments.api import router as comment_router

api = NinjaExtraAPI()  # django-ninja-jwt
api.register_controllers(NinjaJWTDefaultController)

api.add_router("/auth", auth_router)
api.add_router("/articles", article_router)
api.add_router("/comments", comment_router)