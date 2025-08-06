import pytest
from articles.models import Article
from tests.conftest import create_user


# -----------------------------------------------------------------------------create
@pytest.mark.django_db
def test_create_article_success(auth_client):
    client, user = auth_client()
    payload = {
        "title": "Test Article",
        "content": "This is a test article."
    }

    response = client.post("/api/articles/", payload, format="json")

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["content"] == payload["content"]
    assert Article.objects.filter(title="Test Article", author=user).exists()


@pytest.mark.django_db
def test_create_article_unauthenticated(api_client):
    payload = {
        "title": "Unauthorized Article",
        "content": "User is not logged in."
    }

    response = api_client.post("/api/articles/", payload, format="json")

    assert response.status_code == 401
    data = response.json()
    assert "Unauthorized" in data["detail"]


@pytest.mark.django_db
def test_create_article_missing_title(auth_client):
    client, _ = auth_client()
    payload = {
        "title": "",
        "content": "This article has no title."
    }

    response = client.post("/api/articles/", payload, format="json")

    assert response.status_code == 422
    data = response.json()
    # print(data)
    assert any(
        "title" in err.get("loc", []) and "at least 1 character" in err.get("msg", "")
        for err in data["detail"]
    ) # ошибка про title

    # {
    #   "detail": [
    #     {
    #       "type": "string_too_short",
    #       "loc": ["body", "data", "title"],
    #       "msg": "String should have at least 1 character",
    #       "ctx": {
    #         "min_length": 1
    #       }
    #     }
    #   ]
    # }


# -----------------------------------------------------------------------------list

@pytest.mark.django_db
def test_list_articles_success(auth_client, create_user):
    client, user = auth_client()
    # пару статей для пользователя
    Article.objects.create(title="Article 1", content="Content 1", author=user)
    Article.objects.create(title="Article 2", content="Content 2", author=user)

    response = client.get("/api/articles/")

    assert response.status_code == 200
    data = response.json()
    # что вернулся список из 2 элементов
    assert isinstance(data, list)
    assert len(data) == 2
    # первые поля первой статьи
    assert data[0]["title"] == "Article 1"
    assert data[0]["content"] == "Content 1"


@pytest.mark.django_db
def test_list_articles_unauthenticated(api_client):
    response = api_client.get("/api/articles/")
    assert response.status_code == 401


# -----------------------------------------------------------------------------get

@pytest.mark.django_db
def test_get_article_success(auth_client):
    client, user = auth_client()
    article = Article.objects.create(
        title="My Article",
        content="Some content",
        author=user
    )

    response = client.get(f"/api/articles/{article.id}/")

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == article.title
    assert data["content"] == article.content
    assert data["id"] == article.id


@pytest.mark.django_db
def test_get_article_unauthenticated(api_client, create_user):
    # пользователя и статью
    user = create_user(username="author")
    article = Article.objects.create(
        title="Secret Article",
        content="Should not be visible to unauthenticated users",
        author=user
    )

    response = api_client.get(f"/api/articles/{article.id}/")

    assert response.status_code == 401


# -----------------------------------------------------------------------------update

@pytest.mark.django_db
def test_update_article_success(auth_client):
    client, user = auth_client()
    article = Article.objects.create(
        title="Old Title",
        content="Old content",
        author=user
    )
    payload = {
        "title": "New Title",
        "content": "Updated content"
    }

    response = client.put(f"/api/articles/{article.id}/", payload, format="json")

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["content"] == payload["content"]
    article.refresh_from_db()
    assert article.title == payload["title"]
    assert article.content == payload["content"]


@pytest.mark.django_db
def test_update_article_forbidden(auth_client, create_user):
    client, _ = auth_client()
    other_user = create_user(username="other", password="pass")
    article = Article.objects.create(
        title="Other's article",
        content="Can't touch this",
        author=other_user
    )
    payload = {
        "title": "Hacked title",
        "content": "Hacked content"
    }

    response = client.put(f"/api/articles/{article.id}/", payload, format="json")

    assert response.status_code == 403
    data = response.json()
    assert data.get("error") == "Forbidden"
    article.refresh_from_db()
    assert article.title == "Other's article"
    assert article.content == "Can't touch this"


# -----------------------------------------------------------------------------delete

@pytest.mark.django_db
def test_delete_article_success(auth_client):
    client, user = auth_client()
    # статью, которую будет удалять её автор
    article = Article.objects.create(
        title="To be deleted",
        content="This will be deleted.",
        author=user
    )
    # удаление статьи
    response = client.delete(f"/api/articles/{article.id}/")

    assert response.status_code == 200
    assert response.json() == {"success": True}
    # статья действительно удалена
    assert not Article.objects.filter(id=article.id).exists()


@pytest.mark.django_db
def test_delete_article_not_found(auth_client):
    client, _ = auth_client()

    # статьи с таким id точно нет
    invalid_id = 9999
    response = client.delete(f"/api/articles/{invalid_id}/")

    assert response.status_code == 404
    data = response.json()

    # структуру ошибки
    assert "detail" in data or "error" in data


@pytest.mark.django_db
def test_delete_article_forbidden(auth_client, create_user):
    client, _ = auth_client()

    # другого пользователя и его статью
    other_user = create_user(username="other_user")
    article = Article.objects.create(
        title="Other's Article",
        content="You shall not delete this",
        author=other_user
    )

    # удалить чужую статью
    response = client.delete(f"/api/articles/{article.id}/")

    assert response.status_code == 403
    data = response.json()
    assert data.get("error") == "Forbidden"
    # cтатья всё ещё существует
    assert Article.objects.filter(id=article.id).exists()




