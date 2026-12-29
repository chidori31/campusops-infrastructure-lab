import pytest


@pytest.fixture
def device(client, employee):
    response = client.post(
        "/devices",
        json={
            "hostname": "patch-demo",
            "device_type": "laptop",
            "serial_number": "LAB-PATCH",
            "ip_address": "192.0.2.1",
            "operating_system": "Linux",
            "owner_id": employee["id"],
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def ticket(client, employee):
    response = client.post(
        "/tickets",
        json={
            "title": "Printer unavailable",
            "description": "Check the lab printer",
            "author_id": employee["id"],
            "assigned_to_id": employee["id"],
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.mark.parametrize(
    ("resource", "field"),
    [
        ("employee", "full_name"),
        ("employee", "email"),
        ("employee", "active"),
        ("device", "status"),
        ("ticket", "title"),
        ("ticket", "description"),
        ("ticket", "priority"),
        ("ticket", "status"),
    ],
)
def test_patch_rejects_null_for_required_columns(client, request, resource, field):
    original = request.getfixturevalue(resource)
    path = f"/{resource}s/{original['id']}"
    response = client.patch(path, json={field: None})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]
    assert client.get(path).json() == original


@pytest.mark.parametrize(
    ("field", "limit"),
    [
        ("serial_number", 100),
        ("operating_system", 100),
        ("status", 50),
        ("ip_address", 45),
    ],
)
def test_device_patch_honors_storage_limits(client, device, field, limit):
    path = f"/devices/{device['id']}"
    response = client.patch(path, json={field: "a" * (limit + 1)})
    assert response.status_code == 422
    assert client.get(path).json() == device
    assert client.patch(path, json={field: "a" * limit}).status_code == 200


def test_patch_distinguishes_omitted_fields_false_and_clear(client, employee, device, ticket):
    for group, original, changes in [
        ("employees", employee, {"department": None, "active": False}),
        (
            "devices",
            device,
            {
                "serial_number": None,
                "ip_address": None,
                "owner_id": None,
                "operating_system": None,
            },
        ),
        ("tickets", ticket, {"assigned_to_id": None}),
    ]:
        path = f"/{group}/{original['id']}"
        assert client.patch(path, json={}).json() == original
        updated = client.patch(path, json=changes)
        assert updated.status_code == 200
        assert updated.json() == original | changes
        assert client.get(path).json() == original | changes


def test_openapi_distinguishes_optional_fields_from_nullable_fields(client):
    schemas = client.get("/openapi.json").json()["components"]["schemas"]
    for schema, nullable in [
        ("EmployeeUpdate", {"department"}),
        ("TicketUpdate", {"assigned_to_id"}),
        ("DeviceUpdate", {"serial_number", "ip_address", "operating_system", "owner_id"}),
    ]:
        model = schemas[schema]
        assert not model.get("required")
        for field, info in model["properties"].items():
            accepts_null = any(item.get("type") == "null" for item in info.get("anyOf", []))
            assert accepts_null == (field in nullable), (schema, field)
            if field not in nullable:
                assert "default" not in info


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("priority", "urgent"),
        ("status", "waiting"),
        ("title", "x"),
        ("description", "no"),
        ("assigned_to_id", "not-an-id"),
    ],
)
def test_invalid_ticket_patch_does_not_apply_other_edits(client, ticket, field, value):
    path = f"/tickets/{ticket['id']}"
    patch = {"title": "Changed title", "priority": "high", field: value}
    assert client.patch(path, json=patch).status_code == 422
    assert client.get(path).json() == ticket


def test_conflicting_serial_number_does_not_persist_other_edits(client, device):
    other = client.post(
        "/devices",
        json={"hostname": "second", "device_type": "laptop", "serial_number": "LAB-2"},
    )
    assert other.status_code == 201
    path = f"/devices/{device['id']}"
    response = client.patch(path, json={"serial_number": "LAB-2", "owner_id": None})
    assert response.status_code == 409
    assert client.get(path).json() == device
    assert client.patch(path, json={"serial_number": "LAB-3"}).status_code == 200
