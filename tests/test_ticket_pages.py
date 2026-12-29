import pytest


@pytest.fixture
def add_ticket(client, employee):
    def create(priority="high"):
        response = client.post(
            "/tickets",
            json={
                "title": "Projector offline",
                "description": "Check the display cable",
                "author_id": employee["id"],
                "priority": priority,
            },
        )
        assert response.status_code == 201
        return response.json()["id"]

    return create


def page(client, **params):
    response = client.get("/tickets", params=params)
    assert response.status_code == 200
    return [ticket["id"] for ticket in response.json()]


def test_insert_between_pages_does_not_repeat_the_last_ticket(client, add_ticket):
    first, second, third, fourth = [add_ticket() for _ in range(4)]
    newest = page(client, limit=2)
    assert newest == [fourth, third]

    add_ticket()
    # Offset pagination still counts from the current head of the queue.
    assert page(client, skip=2, limit=2) == [third, second]
    assert page(client, before_id=newest[-1], limit=2) == [second, first]


def test_deleted_boundary_and_filters(client, add_ticket):
    oldest, other = add_ticket(), add_ticket()
    resolved = add_ticket()
    add_ticket(priority="low")
    newest = add_ticket()
    changed = client.patch(f"/tickets/{resolved}", json={"status": "resolved"})
    assert changed.status_code == 200

    filters = {"status": "open", "priority": "high", "limit": 1}
    boundary = page(client, **filters)[-1]
    assert boundary == newest
    assert client.delete(f"/tickets/{boundary}").status_code == 204

    next_page = page(client, before_id=boundary, skip=0, **filters)
    assert next_page == [other]
    assert page(client, before_id=next_page[-1], **filters) == [oldest]


def test_cursor_is_exclusive(client, add_ticket):
    add_ticket()
    assert page(client, before_id=1) == []


@pytest.mark.parametrize(
    "params",
    [
        {"before_id": 0},
        {"before_id": -1},
        {"before_id": "later"},
        {"before_id": 2**31},
        {"before_id": 42, "skip": 1},
    ],
)
def test_invalid_ticket_pagination_returns_422(client, params):
    response = client.get("/tickets", params=params)
    assert response.status_code == 422
    field = "skip" if "skip" in params else "before_id"
    assert response.json()["detail"][0]["loc"] == ["query", field]
