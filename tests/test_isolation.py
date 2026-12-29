import pytest
from sqlalchemy import select

from app.db import SessionLocal
from app.models import Employee
from tests.database import require_test_database


@pytest.mark.parametrize(
    ("environment", "database"),
    [
        ("development", "campusops_test"),
        ("testing", "campusops"),
        ("testing", "other_test"),
        ("production", "campusops"),
    ],
)
def test_requires_both_testing_environment_and_database(environment, database):
    with pytest.raises(RuntimeError, match="campusops_test"):
        require_test_database(environment, database)


def test_api_commit_stays_private_to_the_test(client, employee):
    # A later HTTP request must observe the commit in the same outer transaction.
    response = client.get(f"/employees/{employee['id']}")
    assert response.status_code == 200
    assert response.json() == employee

    # A separate database connection must never observe the fixture row.
    with SessionLocal() as observer:
        query = select(Employee.id).where(Employee.id == employee["id"])
        assert observer.scalar(query) is None
