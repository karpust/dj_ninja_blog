import logging

from ninja import Router
from typing import List
from django.shortcuts import get_object_or_404
from ninja_jwt.authentication import JWTAuth

from .models import Article
from .schemas import ArticleIn, ArticleOut, ErrorOut, SuccessOut

router = Router(tags=["articles"], auth=JWTAuth())
# tags=["articles"] - группировка эндпоинтов в доке openapi
# auth=JWTAuth() - любой запрос к /articles/ доступ по jwt


logger = logging.getLogger("articles")


@router.post("/", response=ArticleOut)
def create_article(request, data: ArticleIn):
    article = Article.objects.create(author=request.user, **data.model_dump())
    logger.info(f"Article created: id={article.id}, author={request.user.username}")
    return article


@router.get("/", response=List[ArticleOut])
def list_articles(request):
    logger.info(f"User {request.user} listed articles")
    return Article.objects.all()


@router.get("/{article_id}/", response=ArticleOut)
def get_article(request, article_id: int):
    logger.info(f"User {request.user} viewed article id={article_id}")
    return get_object_or_404(Article, id=article_id)


@router.put("/{article_id}/", response={200: ArticleOut, 403: ErrorOut})
def update_article(request, article_id: int, data: ArticleIn):
    article = get_object_or_404(Article, id=article_id)
    if article.author != request.user:
        logger.warning(f"User {request.user} tried to update article id={article_id} without permission")
        return 403, {"error": "Forbidden"}
    for attr, value in data.model_dump().items():
        setattr(article, attr, value)
    article.save()
    logger.info(f"Article updated: id={article.id} by user {request.user.username}")
    return article


@router.delete("/{article_id}/", response={200: SuccessOut, 403: ErrorOut})
def delete_article(request, article_id: int):
    article = get_object_or_404(Article, id=article_id)
    if article.author != request.user:
        logger.warning(f"User {request.user} tried to delete article id={article_id} without permission")
        return 403, {"error": "Forbidden"}
    article.delete()
    logger.info(f"Article deleted: id={article_id} by user {request.user.username}")
    return {"success": True}
