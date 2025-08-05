from ninja import Router
from typing import List
from django.shortcuts import get_object_or_404
from ninja_jwt.authentication import JWTAuth

from .models import Article
from .schemas import ArticleIn, ArticleOut, ErrorOut, SuccessOut

router = Router(tags=["articles"], auth=JWTAuth())
# tags=["articles"] - группировка эндпоинтов в доке openapi
# auth=JWTAuth() - любой запрос к /articles/ доступ по jwt


@router.post("/", response=ArticleOut)
def create_article(request, data: ArticleIn):
    article = Article.objects.create(author=request.user, **data.model_dump())
    return article


@router.get("/", response=List[ArticleOut])
def list_articles(request):
    return Article.objects.all()


@router.get("/{article_id}/", response=ArticleOut)
def get_article(request, article_id: int):
    return get_object_or_404(Article, id=article_id)


@router.put("/{article_id}/", response={200: ArticleOut, 403: ErrorOut})
def update_article(request, article_id: int, data: ArticleIn):
    article = get_object_or_404(Article, id=article_id)
    if article.author != request.user:
        return 403, {"error": "Forbidden"}
    for attr, value in data.model_dump().items():
        setattr(article, attr, value)
    article.save()
    return article


@router.delete("/{article_id}/", response={200: SuccessOut, 403: ErrorOut})
def delete_article(request, article_id: int):
    article = get_object_or_404(Article, id=article_id)
    if article.author != request.user:
        return 403, {"error": "Forbidden"}
    article.delete()
    return {"success": True}
