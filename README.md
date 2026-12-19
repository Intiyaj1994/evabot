# EVABOT Employee Profile API

A small FastAPI service that manages synthetic employee data in PostgreSQL. It is the first part of the EVABOT Employee Profile & Policy API.

## Endpoints
- `GET /health`: checks the API is running
- `GET /me/profile`: returns the caller's profile (send header `Employee-Id`)
- `POST /employees`: adds an employee
- `PUT /employees/{employee_id}`: updates an employee
- `DELETE /employees/{employee_id}`: deletes an employee

## Setup
1. Start the PostgreSQL server (needed again after every restart):
   `~/pgenv/bin/pg_ctl -D ~/pgdata -l ~/pgdata/log.txt start`

   Check it is running: `~/pgenv/bin/pg_ctl -D ~/pgdata status`
   Stop it: `~/pgenv/bin/pg_ctl -D ~/pgdata stop`

   First time only, load the table and synthetic data:
   `~/pgenv/bin/psql -U evabot -d evabot -f docs/schema.sql`
2. Copy `.env.example` to `.env` and set your database password:
   `cp .env.example .env`
3. Install packages: `pip install -r requirements.txt`
4. Run: `uvicorn app.main:app --reload`
5. Open the API docs: http://127.0.0.1:8000/docs

## Example
curl -H "Employee-Id: E001" http://127.0.0.1:8000/me/profile

## Responses
- `200`: success
- `404`: employee not found
- `409`: employee ID already exists
- `422`: missing header or invalid body
- `503`: database unavailable

## Tests
`pytest -v` runs 9 tests (latest results in `docs/test-report.txt`). PostgreSQL must be running.

## Project structure
- `app/main.py`: API endpoints, logging and error handling
- `app/models.py`: Pydantic models
- `app/data.py`: database connection and queries
- `tests/test_api.py`: automated tests
- `docs/schema.sql`: table and synthetic data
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