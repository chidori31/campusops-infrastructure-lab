# CampusOps

[По-русски](README.md) · [Isolated test stack](compose.test.yaml) · [API tests](tests)

A FastAPI and PostgreSQL lab for IT support. Manage employees, assign devices and follow a support ticket from creation to resolution and reopening. The optional infrastructure exercises in the Russian guide cover Active Directory and Zabbix.

**[What does PATCH do to a device owner?](https://chidori31.github.io/chidori31/campusops/#patch-omit)** Compare an omitted `owner_id` with [an explicit `null`](https://chidori31.github.io/chidori31/campusops/#patch-clear). Then [include a duplicate serial number](https://chidori31.github.io/chidori31/campusops/#patch-conflict). The recorded test responses show that after HTTP 409 both the previous serial and the owner are intact.

## Exercise the API locally

Use Docker Compose with Linux containers. From a fresh checkout, run the two commands below in order. Allow the first to finish before running the second.

```sh
docker compose --env-file .env.example -f compose.test.yaml --profile test up --build --exit-code-from tests
docker compose --env-file .env.example -f compose.test.yaml --profile test down
```

The first command starts PostgreSQL 18 and a test container on an internal network. Alembic creates the schema. The tests call the API with FastAPI TestClient and print a coverage report. The second command removes the stopped test containers and network. This mode publishes no host ports, uses temporary database storage and needs no personal `.env` file or directory service.

## Page through a live support queue

`GET /tickets` returns an array in descending ID order. Suppose a page contains open, high-priority tickets `14` and `13`. While you read it, ticket `15` arrives. Passing `skip=2` now returns `13` again. To continue with older tickets, pass the **last ID you received** and keep the same filters.

```http
GET /tickets?status=open&priority=high&limit=2
GET /tickets?status=open&priority=high&limit=2&before_id=13
```

The second request returns matching IDs below `13` even if ticket `13` has been deleted. Stop on an empty page. To see newer tickets, start again without `before_id`. Changes to status or priority can change the matching set between requests.

Existing `skip` pagination is still available. A positive `skip` together with `before_id` returns HTTP 422. [Run the insert and delete examples](tests/test_ticket_pages.py) with the test stack above.

## Inspect the behavior

- [Ticket lifecycle](tests/test_tickets.py) checks when the closing timestamp appears and when it is cleared.
- [Partial updates](tests/test_patch.py) verify that omitted fields retain their value, an assignee can be cleared and required columns reject null with HTTP 422. A duplicate serial number returns 409 and rolls back the update.
- [Health probes](tests/test_system.py) distinguish a live process from a reachable database. The failure test simulates an unavailable database.
- [Transaction isolation](tests/test_isolation.py) shows that later requests in a test can see committed changes while an independent connection cannot. Each test uses an outer transaction that rolls back without truncating tables.

Keep this lab on a local test system with synthetic data. Use a disposable database for testing. Schema migrations run before pytest, and PostgreSQL sequences can advance across tests.
