# Week 2: HR database and REST APIs

## Goal
Build a multi-country HR database, and share profiles, policies and holidays through the API.

## What was built

| Part | Details |
|---|---|
| Database | New tables: `grades`, `locations`, `holidays`, `policies`, `idempotency_keys` |
| Reporting lines | Each employee can have a manager |
| Profile | Returns the manager's name, not an ID |
| Holidays | `GET /v1/holidays`, filtered by country |
| Policies | `GET /v1/policies` shows the policies in force today |
| Policy history | `GET /v1/policies/{policy_code}/versions` |
| New policy | `POST /v1/policies` with an `Idempotency-Key` |
| Migrations | Alembic saves each database change as a file |

## How the main features work
- **Pagination:** `limit` is the page size (1 to 100) and `offset` is how many rows to skip. The response includes `total`.
- **Versioning:** new URLs start with `/v1`. Old versions of a policy are kept, not overwritten.
- **Idempotency:** sending the same request again with the same key returns the first result and creates nothing new.
- **Safe delete:** an employee who still manages others can't be deleted (`409`).

## Performance
Measured on 100,000 synthetic employees:

| Query | Time |
|---|---|
| A manager's team, without an index | 36.37 ms |
| A manager's team, with an index | 0.07 ms |

See the [performance notes](performance-notes.md).

## Testing
25 tests passed when Week 2 was submitted. After the improvements below there are 70. See the [test report](test-report.txt).

| File | What it checks |
|---|---|
| `tests/test_api.py` | Health, profile, and adding, updating and deleting employees |
| `tests/test_week2.py` | Managers, holidays, policies, pages, idempotency and database errors |
| `tests/test_security.py` | Missing keys, wrong keys, and what a reader can do |
| `tests/test_validation.py` | Wrong emails, salaries, names and IDs |

The tests use their own test data, so they never change the real employees.

## Improvements after review

| Feedback | What changed |
|---|---|
| Security | API keys for admin and reader, input checks, and a [privacy document](../compliance.md) |
| Reliability | Wrong data is refused, and the app stops waiting for the database after 5 seconds |
| Coding standards | Database errors are handled in one place, not in every endpoint |
| Maintainability | Fixed package versions, shared test setup and an [architecture document](../architecture.md) |
| Testing evidence | 45 more tests |

## Deliverables
- [Table diagram (ERD)](../erd.md)
- SQL scripts: [schema](../schema.sql), [data](../seed.sql) and [migrations](../../migrations/versions)
- [API collection](../evabot.postman_collection.json)
- [Performance notes](performance-notes.md)
- [API tests](../../tests)

## Known limits
- Anyone with a read key can open any employee's profile.
- Pages very far from the start are slow.

## Testing
50 tests passed: 25 from the Week 2 submission and 25 security tests added after review. See the [test report](test-report.txt).