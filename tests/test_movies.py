def test_create_movie_success(client):
    payload = {
        "title": "Inception",
        "genres": "Action|Sci-Fi",
        "release_year": 2010,
    }

    response = client.post("/movies/", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Inception"
    assert data["genres"] == "Action|Sci-Fi"
    assert data["release_year"] == 2010


def test_create_movie_duplicate_returns_400(client, movie_factory):
    movie_factory(title="Inception", genres="Action|Sci-Fi", release_year=2010)

    response = client.post(
        "/movies/",
        json={
            "title": "Inception",
            "genres": "Action|Sci-Fi",
            "release_year": 2010,
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Movie already exists"


def test_list_movies_returns_all_movies(client, movie_factory):
    movie_factory(title="Movie 1", release_year=2001)
    movie_factory(title="Movie 2", release_year=2002)

    response = client.get("/movies/")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert {item["title"] for item in data} == {"Movie 1", "Movie 2"}


def test_get_movie_by_id_success(client, movie_factory):
    movie = movie_factory(title="Interstellar", release_year=2014)

    response = client.get(f"/movies/{movie.id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Interstellar"


def test_get_movie_by_id_not_found_returns_404(client):
    response = client.get("/movies/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Movie not found"
