import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.config import settings
from app.db import SessionLocal, engine, get_db
from app.main import app
from tests.database import require_test_database


@pytest.fixture
def api_transaction(monkeypatch):
    """Keep request commits inside a transaction owned by this test."""
    require_test_database(settings.app_env, settings.postgres_db)
    with engine.connect() as connection:
        transaction = connection.begin()
        try:
            actual = connection.scalar(text("SELECT current_database()"))
            require_test_database(settings.app_env, actual)

            def isolated_session():
                with SessionLocal(
                    bind=connection,
                    join_transaction_mode="create_savepoint",
                ) as session:
                    yield session

            monkeypatch.setitem(app.dependency_overrides, get_db, isolated_session)
            yield
        finally:
            transaction.rollback()


@pytest.fixture
def client(api_transaction):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def employee_payload():
    return {
        "username": "tivanov",
        "full_name": "Test Ivanov",
        "email": "tivanov@corp.lab",
        "department": "IT",
    }


@pytest.fixture
def employee(client, employee_payload):
    response = client.post(
        "/employees",
        json=employee_payload,
    )

    assert response.status_code == 201

    return response.json()
