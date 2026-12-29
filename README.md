# EVABOT Employee Profile & Policy API

EVABOT is an HR API built with FastAPI and PostgreSQL. It gives employee profiles, public holidays and company policies for several countries. All data is synthetic. The project grows every week in this repository.

## What it does

- Shows an employee's profile with their manager's name
- Lets an admin add, update and delete employees
- Lists public holidays by country
- Lists the policies in force today, and keeps every old version
- Protects the data with two API keys: admin and read-only
- Refuses wrong data, such as an invalid email or a negative salary

## Documentation

| Document | What it covers |
|---|---|
| [Architecture](docs/architecture.md) | How the project works and the design decisions |
| [Table diagram](docs/erd.md) | All tables and columns |
| [Privacy and compliance](docs/compliance.md) | Personal data, and how it is protected |
| [API collection](docs/evabot.postman_collection.json) | Requests for Postman |

## Weekly work

| Week | Topic | Details |
|---|---|---|
| 1 | Engineering baseline | [docs/week-01](docs/week-01/README.md) |
| 2 | HR database and REST APIs | [docs/week-02](docs/week-02/README.md) |

## Architecture

```mermaid
flowchart LR
    Caller[Caller] -->|X-API-Key| Security[Key check<br>security.py]
    Security --> Main[Profile and employees<br>main.py]
    Security --> Holidays[Holidays<br>holidays.py]
    Security --> Policies[Policies<br>policies.py]
    Main --> Data[Database access<br>data.py]
    Holidays --> Data
    Policies --> Data
    Data --> DB[(PostgreSQL)]
```

## How a request is checked

```mermaid
flowchart TD
    A[Request] --> B{Is the key correct?}
    B -->|No| C[401 Missing or wrong key]
    B -->|Yes| D{Does it change data?}
    D -->|No| F{Is the input valid?}
    D -->|Yes| E{Is it the admin key?}
    E -->|No| G[403 Only the admin can change data]
    E -->|Yes| F
    F -->|No| H[422 Wrong input]
    F -->|Yes| I[Run the SQL and return JSON]
```

`/health` is the only endpoint that works without a key.

## Database

```mermaid
erDiagram
    grades |o--o{ employees : "grade of"
    locations |o--o{ employees : "location of"
    employees |o--o{ employees : "manages"
    policies |o--o{ idempotency_keys : "created with"
```

| Table | Stores |
|---|---|
| `employees` | Employees, linked to a grade, a location and a manager |
| `grades` | Job levels |
| `locations` | Cities and countries |
| `holidays` | Public holidays for each country |
| `policies` | Every version of each policy |
| `idempotency_keys` | Keys already used to create a policy |

`holidays` has no link to other tables.

## Endpoints

| Method | Path | Who | Purpose |
|---|---|---|---|
| GET | `/health` | Everyone | Check that the API is running |
| GET | `/me/profile` | Reader, admin | Show one profile (`Employee-Id` header) |
| POST | `/employees` | Admin | Add an employee |
| PUT | `/employees/{employee_id}` | Admin | Update an employee |
| DELETE | `/employees/{employee_id}` | Admin | Delete an employee |
| GET | `/v1/holidays` | Reader, admin | List holidays (`country`, `limit`, `offset`) |
| GET | `/v1/policies` | Reader, admin | List policies in force today (`country`, `limit`, `offset`) |
| GET | `/v1/policies/{policy_code}/versions` | Reader, admin | List all versions of one policy |
| POST | `/v1/policies` | Admin | Create a policy version (`Idempotency-Key` header) |

## Main features

**Pagination.** `limit` is the page size (1 to 100, default 10), and `offset` is how many rows to skip. The response includes the `total`.

**Versioning.** New URLs start with `/v1`. A new policy version doesn't overwrite the old one.

**Reporting manager.** The profile returns the manager's name, not an ID. It's empty for an employee with no manager.

**Idempotency.** Sending the same request twice doesn't create two policies:

```mermaid
flowchart TD
    A[POST /v1/policies with a key] --> B{Was this key used before?}
    B -->|No| F{Does this policy version exist?}
    F -->|No| C[Create the policy: 201]
    F -->|Yes| G[Refuse: 409]
    B -->|Yes| D{Is the data the same?}
    D -->|Yes| E[Return the first result: 200]
    D -->|No| H[Refuse: 422]
```

## Setup

You need Linux. The project is tested with Python 3.14 and PostgreSQL 19.

1. Install PostgreSQL (no sudo needed):

```
cd ~
curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xvj bin/micromamba
~/bin/micromamba create -p ~/pgenv -c conda-forge postgresql -y
```

2. Create the `evabot` user and database. It asks you to choose a password:

```
~/pgenv/bin/initdb -D ~/pgdata -U evabot -W
~/pgenv/bin/pg_ctl -D ~/pgdata -l ~/pgdata/log.txt start
~/pgenv/bin/createdb -U evabot -h localhost evabot
```

3. In the project folder, install the packages and create the settings file:

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

4. Fill in `.env`:

| Setting | Meaning |
|---|---|
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` | Where the database is |
| `DB_PASSWORD` | The password from step 2 |
| `ADMIN_API_KEY` | Key that can read and write |
| `READ_API_KEY` | Key that can only read |

Run this once for each API key. The app doesn't start if a key is missing or if both are the same:

```
python -c "import secrets; print(secrets.token_hex(32))"
```

5. Create the tables and load the data, in this order:

```
~/pgenv/bin/psql -U evabot -d evabot -h localhost -f docs/schema.sql
python -m alembic upgrade head
~/pgenv/bin/psql -U evabot -d evabot -h localhost -f docs/seed.sql
```

6. Start the API, then open http://127.0.0.1:8000/docs

```
uvicorn app.main:app --reload
```

After a computer restart, start the database again:

```
~/pgenv/bin/pg_ctl -D ~/pgdata -l ~/pgdata/log.txt start
```

## Examples

Read a profile:

```
curl -H "X-API-Key: YOUR_READ_KEY" -H "Employee-Id: E001" http://127.0.0.1:8000/me/profile
```

```json
{
  "employee_id": "E001",
  "name": "Asha Rao",
  "email": "asha.rao@example.com",
  "department": "Finance",
  "job_title": "Analyst",
  "manager_name": "Meera Shah"
}
```

List the first 5 holidays in India:

```
curl -H "X-API-Key: YOUR_READ_KEY" "http://127.0.0.1:8000/v1/holidays?country=IN&limit=5&offset=0"
```

On the `/docs` page, click **Authorize** and paste a key to try the endpoints in the browser.

## Response codes

| Code | Meaning |
|---|---|
| `200` | Success |
| `201` | Policy created |
| `401` | Missing or wrong API key |
| `403` | A reader tried to change data |
| `404` | Employee or policy not found |
| `409` | Already exists, or the employee still manages others |
| `422` | Wrong or missing input |
| `503` | Database unavailable |

## Tests

PostgreSQL must be running.

```
pytest -v
```

All 70 tests pass. See the [latest test report](docs/week-02/test-report.txt).

| File | Checks |
|---|---|
| `tests/test_api.py` | Health, profile and employee changes |
| `tests/test_week2.py` | Managers, holidays, policies, pages, idempotency and database errors |
| `tests/test_security.py` | Missing keys, wrong keys, and what a reader can do |
| `tests/test_validation.py` | Wrong emails, salaries, names and IDs |

The tests use their own test data, so they never change the real employees.

## Project structure

```
EVABOT/
├── app/
│   ├── main.py          starts the app; profile and employee endpoints; error handling
│   ├── holidays.py      holidays endpoint
│   ├── policies.py      policies, versions and idempotency
│   ├── security.py      API keys and roles
│   ├── models.py        input and output models, with the data checks
│   └── data.py          database connection and queries
├── migrations/          database changes, in order
├── tests/
│   ├── conftest.py      shared test setup
│   └── test_*.py        automated tests
├── docs/
│   ├── architecture.md
│   ├── compliance.md
│   ├── erd.md
│   ├── schema.sql       first table and first two employees
│   ├── seed.sql         the rest of the synthetic data
│   ├── evabot.postman_collection.json
│   ├── week-01/
│   └── week-02/
├── .env.example         example settings, without real secrets
└── requirements.txt     Python packages with fixed versions
```

## Security

- Keys and passwords are in `.env`, which is not uploaded to GitHub.
- The admin can change data, and readers can only read.
- Emails, salaries and employee IDs are checked before they are saved.
- SQL uses parameters, which prevents SQL injection.
- The profile never returns the salary.
- Privacy is explained in [docs/compliance.md](docs/compliance.md).

## Failure handling and logging

- Every known error returns a clear code instead of crashing.
- Database errors are handled in one place, `app/main.py`, for every endpoint.
- If the database is down, the API returns `503 Database unavailable`. It waits 5 seconds at most for a connection.
- Employee changes, new policies and refused requests are logged. Keys and passwords are never logged.

## Performance and cost

- Queries select only the columns they need.
- `employee_id` is the primary key, so finding an employee uses an index.
- An index on the manager column cut one query from 36.37 ms to 0.07 ms on 100,000 test rows. See the [performance notes](docs/week-02/performance-notes.md).
- Everything runs locally on free, open-source tools, so there is no hosting cost.

## Known limits

- Anyone with a read key can open any employee's profile, because the key doesn't show which person is asking.
- The app connects to the database as a superuser.
- Each request opens its own database connection. A connection pool would be faster with many users.
- Pages very far from the start are slow.

