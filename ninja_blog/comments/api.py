from ninja import Router
from typing import List
from ninja_jwt.authentication import JWTAuth
from django.shortcuts import get_object_or_404

from .models import Comment
from .schemas import CommentIn, CommentOut, ErrorOut, SuccessOut
from articles.models import Article


router = Router(tags=["comments"], auth=JWTAuth())


@router.post("/", response=CommentOut)
def create_comment(request, data: CommentIn):
    article = get_object_or_404(Article, id=data.article_id)
    comment = Comment.objects.create(
        content=data.content,
        article=article,
        author=request.user
    )
    return comment


@router.get("/", response=List[CommentOut])
def list_comments(request):
    return Comment.objects.all()


@router.get("/{comment_id}/", response=CommentOut)
def get_comment(request, comment_id: int):
    return get_object_or_404(Comment, id=comment_id)


@router.put("/{comment_id}/", response={200: CommentOut, 403: ErrorOut})
def update_comment(request, comment_id: int, data: CommentIn):
    comment = get_object_or_404(Comment, id=comment_id)
    if comment.author != request.user:
        return 403, {"error": "Forbidden"}
    comment.content = data.content
    comment.save()
    return comment


@router.delete("/{comment_id}/", response={200: SuccessOut, 403: ErrorOut})
def delete_comment(request, comment_id: int):
    comment = get_object_or_404(Comment, id=comment_id)
    if comment.author != request.user:
        return 403, {"error": "Forbidden"}
    comment.delete()
    return {"success": True}
