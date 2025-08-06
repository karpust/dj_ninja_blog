import pytest
from comments.models import Comment
from articles.models import Article


# ----------------------------------------------------------------------------- CREATE

@pytest.mark.django_db
def test_create_comment_success(auth_client):
    client, user = auth_client()
    article = Article.objects.create(title="Test Article", content="Some content", author=user)
    payload = {
        "content": "This is a test comment.",
        "article_id": article.id
    }

    response = client.post("/api/comments/", payload, format="json")

    assert response.status_code == 200
    data = response.json()
    assert data["content"] == payload["content"]
    assert data["article_id"] == article.id
    assert Comment.objects.filter(content=payload["content"], author=user, article=article).exists()


@pytest.mark.django_db
def test_create_comment_unauthenticated(api_client, create_user):
    user = create_user(username="author")
    article = Article.objects.create(title="Article", content="...", author=user)
    payload = {
        "content": "Unauthorized comment",
        "article_id": article.id
    }

    response = api_client.post("/api/comments/", payload, format="json")

    assert response.status_code == 401
    data = response.json()
    assert "Unauthorized" in data["detail"]


@pytest.mark.django_db
def test_create_comment_missing_content(auth_client):
    client, user = auth_client()
    article = Article.objects.create(title="Article", content="...", author=user)
    payload = {
        "content": "",
        "article_id": article.id
    }

    response = client.post("/api/comments/", payload, format="json")

    assert response.status_code == 422
    data = response.json()
    assert any(
        "content" in err.get("loc", []) and "at least 1 character" in err.get("msg", "")
        for err in data["detail"]
    )


# ----------------------------------------------------------------------------- LIST

@pytest.mark.django_db
def test_list_comments_success(auth_client):
    client, user = auth_client()
    article = Article.objects.create(title="Article", content="...", author=user)
    Comment.objects.create(content="Comment 1", article=article, author=user)
    Comment.objects.create(content="Comment 2", article=article, author=user)

    response = client.get("/api/comments/")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2


@pytest.mark.django_db
def test_list_comments_unauthenticated(api_client):
    response = api_client.get("/api/comments/")
    assert response.status_code == 401


# ----------------------------------------------------------------------------- GET


@pytest.mark.django_db
def test_get_comment_success(auth_client):
    client, user = auth_client()
    article = Article.objects.create(title="Article", content="...", author=user)
    comment = Comment.objects.create(content="Nice post!", article=article, author=user)

    response = client.get(f"/api/comments/{comment.id}/")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == comment.id
    assert data["content"] == comment.content
    assert data["article_id"] == article.id



@pytest.mark.django_db
def test_get_comment_unauthenticated(api_client, create_user):
    user = create_user()
    article = Article.objects.create(title="A", content="...", author=user)
    comment = Comment.objects.create(content="Private", article=article, author=user)

    response = api_client.get(f"/api/comments/{comment.id}/")

    assert response.status_code == 401


# ----------------------------------------------------------------------------- UPDATE

@pytest.mark.django_db
def test_update_comment_success(auth_client):
    client, user = auth_client()
    article = Article.objects.create(title="Article", content="...", author=user)
    comment = Comment.objects.create(content="Initial comment", article=article, author=user)
    payload = {
        "content": "Updated comment",
        "article_id": article.id
    }

    response = client.put(f"/api/comments/{comment.id}/", payload, format="json")

    assert response.status_code == 200
    data = response.json()
    assert data["content"] == payload["content"]
    comment.refresh_from_db()
    assert comment.content == payload["content"]


@pytest.mark.django_db
def test_update_comment_forbidden(auth_client, create_user):
    client, _ = auth_client()
    other_user = create_user(username="other_user")
    article = Article.objects.create(title="Article", content="...", author=other_user)
    comment = Comment.objects.create(
        content="Original comment",
        article=article,
        author=other_user
    )
    payload = {
        "content": "Malicious update",
        "article_id": article.id
    }

    response = client.put(f"/api/comments/{comment.id}/", payload, format="json")

    assert response.status_code == 403
    data = response.json()
    assert data.get("error") == "Forbidden"
    comment.refresh_from_db()
    assert comment.content == "Original comment"


# ----------------------------------------------------------------------------- DELETE

@pytest.mark.django_db
def test_delete_comment_success(auth_client):
    client, user = auth_client()
    article = Article.objects.create(title="Article", content="...", author=user)
    comment = Comment.objects.create(content="Delete me", article=article, author=user)

    response = client.delete(f"/api/comments/{comment.id}/")

    assert response.status_code == 200
    assert response.json() == {"success": True}
    assert not Comment.objects.filter(id=comment.id).exists()


@pytest.mark.django_db
def test_delete_comment_forbidden(auth_client, create_user):
    client, _ = auth_client()
    other_user = create_user(username="other_user")
    article = Article.objects.create(title="Article", content="...", author=other_user)
    comment = Comment.objects.create(content="Don't delete me", article=article, author=other_user)

    response = client.delete(f"/api/comments/{comment.id}/")

    assert response.status_code == 403
    data = response.json()
    assert data.get("error") == "Forbidden"
    assert Comment.objects.filter(id=comment.id).exists()
