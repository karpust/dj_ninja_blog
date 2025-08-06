import logging

from ninja import Router
from typing import List
from ninja_jwt.authentication import JWTAuth
from django.shortcuts import get_object_or_404

from .models import Comment
from .schemas import CommentIn, CommentOut, ErrorOut, SuccessOut
from articles.models import Article


router = Router(tags=["comments"], auth=JWTAuth())
logger = logging.getLogger("comments")


@router.post("/", response=CommentOut)
def create_comment(request, data: CommentIn):
    article = get_object_or_404(Article, id=data.article_id)
    comment = Comment.objects.create(
        content=data.content,
        article=article,
        author=request.user
    )
    logger.info(f"Comment created: id={comment.id}, author={request.user.username}, article_id={article.id}")
    return comment


@router.get("/", response=List[CommentOut])
def list_comments(request):
    logger.info(f"User {request.user} listed comments")
    return Comment.objects.all()


@router.get("/{comment_id}/", response=CommentOut)
def get_comment(request, comment_id: int):
    logger.info(f"User {request.user} viewed comment id={comment_id}")
    return get_object_or_404(Comment, id=comment_id)


@router.put("/{comment_id}/", response={200: CommentOut, 403: ErrorOut})
def update_comment(request, comment_id: int, data: CommentIn):
    comment = get_object_or_404(Comment, id=comment_id)
    if comment.author != request.user:
        logger.warning(f"User {request.user} tried to update comment id={comment_id} without permission")
        return 403, {"error": "Forbidden"}
    comment.content = data.content
    comment.save()
    logger.info(f"Comment updated: id={comment.id} by user {request.user.username}")
    return comment


@router.delete("/{comment_id}/", response={200: SuccessOut, 403: ErrorOut})
def delete_comment(request, comment_id: int):
    comment = get_object_or_404(Comment, id=comment_id)
    if comment.author != request.user:
        logger.warning(f"User {request.user} tried to delete comment id={comment_id} without permission")
        return 403, {"error": "Forbidden"}
    comment.delete()
    logger.info(f"Comment deleted: id={comment_id} by user {request.user.username}")
    return {"success": True}
