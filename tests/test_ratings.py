def test_create_rating_success(client, user_factory, movie_factory):
    user = user_factory("alice")
    movie = movie_factory("Inception", "Action|Sci-Fi", 2010)

    response = client.post(
        "/ratings/",
        json={"user_id": user.id, "movie_id": movie.id, "rating": 4.5},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == user.id
    assert data["movie_id"] == movie.id
    assert data["rating"] == 4.5


def test_create_rating_user_not_found_returns_404(client, movie_factory):
    movie = movie_factory("Inception", "Action|Sci-Fi", 2010)

    response = client.post(
        "/ratings/",
        json={"user_id": 999, "movie_id": movie.id, "rating": 4.0},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_create_rating_movie_not_found_returns_404(client, user_factory):
    user = user_factory("alice")

    response = client.post(
        "/ratings/",
        json={"user_id": user.id, "movie_id": 999, "rating": 4.0},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Movie not found"


def test_create_rating_duplicate_pair_returns_400(client, user_factory, movie_factory, rating_factory):
    user = user_factory("alice")
    movie = movie_factory("Inception", "Action|Sci-Fi", 2010)
    rating_factory(user.id, movie.id, 4.0)

    response = client.post(
        "/ratings/",
        json={"user_id": user.id, "movie_id": movie.id, "rating": 5.0},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Rating for this user and movie already exists"


def test_list_ratings_returns_all(client, user_factory, movie_factory, rating_factory):
    user = user_factory("alice")
    movie_1 = movie_factory("Movie 1", "Drama", 2001)
    movie_2 = movie_factory("Movie 2", "Comedy", 2002)
    rating_factory(user.id, movie_1.id, 3.5)
    rating_factory(user.id, movie_2.id, 4.5)

    response = client.get("/ratings/")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_user_ratings_returns_only_user_ratings(client, user_factory, movie_factory, rating_factory):
    user_1 = user_factory("alice")
    user_2 = user_factory("bob")
    movie_1 = movie_factory("Movie 1", "Drama", 2001)
    movie_2 = movie_factory("Movie 2", "Comedy", 2002)
    rating_factory(user_1.id, movie_1.id, 3.5)
    rating_factory(user_2.id, movie_2.id, 4.5)

    response = client.get(f"/ratings/users/{user_1.id}")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["user_id"] == user_1.id


def test_get_user_ratings_user_not_found_returns_404(client):
    response = client.get("/ratings/users/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
