# EVABOT Employee Profile API

A small FastAPI service that manages synthetic employee data in PostgreSQL. It is the first part of the EVABOT Employee Profile & Policy API.

## Endpoints
- `GET /health`: checks the API is running
- `GET /me/profile`: returns the caller's profile (send header `Employee-Id`)
- `POST /employees`: adds an employee
- `PUT /employees/{employee_id}`: updates an employee
- `DELETE /employees/{employee_id}`: deletes an employee
- `GET /v1/holidays`: lists holidays (`country`, `limit`, `offset`)
- `GET /v1/policies`: lists the policies in force today (`country`, `limit`, `offset`)
- `GET /v1/policies/{policy_code}/versions`: lists every version of a policy
- `POST /v1/policies`: creates a policy version (send header `Idempotency-Key`)

## Setup

1. Install PostgreSQL (no sudo needed):
```
cd ~
curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xvj bin/micromamba
~/bin/micromamba create -p ~/pgenv -c conda-forge postgresql -y
```
2. First time only, create the `evabot` user and database. It asks you to choose a password:
```
~/pgenv/bin/initdb -D ~/pgdata -U evabot -W
~/pgenv/bin/pg_ctl -D ~/pgdata -l ~/pgdata/log.txt start
~/pgenv/bin/createdb -U evabot -h localhost evabot
```
3. In the project folder, install the packages and create your settings file:
```
pip install -r requirements.txt
cp .env.example .env
```
   Then write your database password in `.env`. The API and Alembic both read it.
4. Create the tables and load the synthetic data, in this order:
```
~/pgenv/bin/psql -U evabot -d evabot -h localhost -f docs/schema.sql
python -m alembic upgrade head
~/pgenv/bin/psql -U evabot -d evabot -h localhost -f docs/seed.sql
```
5. Run the API: `uvicorn app.main:app --reload`
6. Open the API docs: http://127.0.0.1:8000/docs

After a restart, start the database again:
`~/pgenv/bin/pg_ctl -D ~/pgdata -l ~/pgdata/log.txt start`

## Example
curl -H "Employee-Id: E001" http://127.0.0.1:8000/me/profile

## Responses
- `200`: success
- `201`: policy created
- `404`: employee or policy not found
- `409`: employee or policy version already exists, or the employee still manages others
- `422`: missing header, invalid value, or an `Idempotency-Key` reused with different data
- `503`: database unavailable

## Tests
`pytest -v` runs 25 tests (latest results in `docs/test-report-week2.txt`). PostgreSQL must be running.

## Project structure
- `app/main.py`: API endpoints, logging and error handling
- `app/models.py`: Pydantic models
- `app/data.py`: database connection and queries
- `app/holidays.py`: holidays endpoint
- `app/policies.py`: policies endpoints and idempotency
- `migrations/`: Alembic database changes
- `tests/`: automated tests
- `docs/schema.sql`: original table and first two employees
- `docs/seed.sql`: the rest of the synthetic data
- `docs/erd.md`: table diagram
- `docs/evabot.postman_collection.json`: API collection for Postman
- `docs/performance-notes.md`: query measurements
- `docs/debugging-log.md`: debugging exercise

## Security notes
- Database settings are in `.env`, which is listed in `.gitignore`, so passwords never reach GitHub.
- `/me/profile` uses a Pydantic model and the SQL never selects `salary`, so private data is not returned.
- All SQL uses parameters (`%s`), which prevents SQL injection.
- All employee data is synthetic.
- Known limit: there is no login yet, so anyone can call the endpoints. Authentication is planned for a later week.

## Failure handling and logging
- Every endpoint returns a clear error code instead of crashing.
- If the database is down, the API returns `503 Database unavailable`.
- Each request is logged, and not-found or failed requests are logged as warnings or errors.

## Performance and cost
- Queries select only the columns needed, not `SELECT *`.
- `employee_id` is the primary key, so lookups use an index and stay fast.
- Each request opens and closes its own connection. That is simple and fine for a small lab, and a connection pool would be the next step for heavy traffic.
- Everything runs locally on free, open-source tools (FastAPI, PostgreSQL), so there is no hosting cost.

## Debugging
See `docs/debugging-log.md`.

## Week 2: HR database

The table diagram is in `docs/erd.md`.

| Table | Purpose |
|---|---|
| `employees` | Employee details, linked to a grade, a location and a manager |
| `grades` | Job levels |
| `locations` | Cities and countries |
| `holidays` | Public holidays for each country |
| `policies` | Every version of each policy, for one country or for all |
| `idempotency_keys` | Keys already used to create a policy |

- **Reporting manager:** `/me/profile` returns `manager_name`, not an ID. It is empty for an employee with no manager.
- **Pagination:** lists accept `limit` (1 to 100, default 10) and `offset`, and return `total`.
- **Versioning:** new endpoints start with `/v1`, and old policy versions are kept.
- **Idempotency:** `POST /v1/policies` needs an `Idempotency-Key` header. Repeating the same request returns the first result and creates nothing new.
