# CampusOps

[По-русски](README.md) · [Isolated test stack](compose.test.yaml) · [API tests](tests)

A FastAPI and PostgreSQL lab for IT support. Manage employees, assign devices and follow a support ticket from creation to resolution and reopening. The optional infrastructure exercises in the Russian guide cover Active Directory and Zabbix.

## Exercise the API locally

Use Docker Compose with Linux containers. From a fresh checkout, run the two commands below in order. Allow the first to finish before running the second.

```sh
docker compose --env-file .env.example -f compose.test.yaml --profile test up --build --exit-code-from tests
docker compose --env-file .env.example -f compose.test.yaml --profile test down
```

The first command starts PostgreSQL 18 and a test container on an internal network. Alembic creates the schema. The tests call the API with FastAPI TestClient and print a coverage report. The second command removes the stopped test containers and network. This mode publishes no host ports, uses temporary database storage and needs no personal `.env` file or directory service.

## Inspect the behavior

- [Ticket lifecycle](tests/test_tickets.py) checks when the closing timestamp appears and when it is cleared.
- [Partial updates](tests/test_patch.py) verify that omitted fields retain their value, an assignee can be cleared and required columns reject null with HTTP 422. A duplicate serial number returns 409 and rolls back the update.
- [Health probes](tests/test_system.py) distinguish a live process from a reachable database. The failure test simulates an unavailable database.
- [Transaction isolation](tests/test_isolation.py) shows that later requests in a test can see committed changes while an independent connection cannot. Each test uses an outer transaction that rolls back without truncating tables.

Keep this lab on a local test system with synthetic data. Use a disposable database for testing. Schema migrations run before pytest, and PostgreSQL sequences can advance across tests.
