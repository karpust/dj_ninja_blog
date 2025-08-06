from ninja import Schema
from pydantic import ConfigDict, constr
from datetime import datetime

class CommentIn(Schema):
    content: constr(min_length=1, max_length=500)
    article_id: int

class CommentOut(Schema):
    id: int
    content: str
    article_id: int
    author_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
    # для корректного создания схемы из Django ORM-объектов


class ErrorOut(Schema):
    error: str

class SuccessOut(Schema):
    success: bool