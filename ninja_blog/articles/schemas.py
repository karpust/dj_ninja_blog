from ninja import Schema
from pydantic import ConfigDict, constr
from datetime import datetime


class ArticleIn(Schema):
    # входная схема, определяет типы данных, которые клиент
    # должен прислать при создании или обновлении ресурса
    title: constr(min_length=1, max_length=255)
    content: constr(min_length=1)


class ArticleOut(Schema):
    # для успешных ответов с данными статьи
    id: int
    title: str
    content: str
    created_at: datetime
    updated_at: datetime
    author_id: int

    model_config = ConfigDict(from_attributes=True)


class ErrorOut(Schema):
    # для ошибок кот. возвращаю из моего кода
    error: str

class SuccessOut(Schema):
    # для простых успешных ответов, типа удаления
    success: bool
