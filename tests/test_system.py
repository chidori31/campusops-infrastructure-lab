def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
    }


def test_readiness_with_postgresql(client):
    response = client.get("/ready")

    assert response.status_code == 200

    assert response.json() == {
        "status": "ready",
        "database": "available",
    }


def test_root(client):
    response = client.get("/")

    assert response.status_code == 200

    body = response.json()

    assert body["name"] == "CampusOps Test"
    assert body["environment"] == "testing"
    assert body["docs"] == "/docs"


def test_readiness_failure_does_not_break_liveness_or_return_internal_details(
    client, monkeypatch
):
    def unavailable():
        raise ConnectionError("synthetic database failure")

    monkeypatch.setattr("app.main.SessionLocal", unavailable)
    assert client.get("/health").json() == {"status": "ok"}
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database is unavailable"}
