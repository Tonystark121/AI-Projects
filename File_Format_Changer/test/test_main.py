def test_home_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "OK"


def test_health_page(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_info_page(client):
    response = client.get("/about")

    assert response.status_code == 200
    assert response.json()["name"] == "File Format Changer"
    assert response.json()["version"] == "0.1.0"
    assert response.json()["description"] == "An API for managing file conversions"


def test_get_all_users(client):
    response = client.get("/users/")

    assert response.status_code == 200
    assert response.json() == {"message": "Get all users"}


def test_get_saved_files(client):
    response = client.get("/files/")

    assert response.status_code == 200
    assert response.json() == {"message": "All files retrieved"}
