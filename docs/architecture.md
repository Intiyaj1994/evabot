# EVABOT architecture

EVABOT is an HR API built with FastAPI and PostgreSQL. It lets callers read employee profiles, holidays and policies, and lets an admin change data. All data is synthetic.

The project grows every week in this one repository.

## 1. Overview

```mermaid
flowchart LR
    Caller[Caller] -->|HTTP + X-API-Key| Security[Key check<br>security.py]
    Security --> Main[Profile and employees<br>main.py]
    Security --> Holidays[Holidays<br>holidays.py]
    Security --> Policies[Policies<br>policies.py]
    Main --> Data[Database access<br>data.py]
    Holidays --> Data
    Policies --> Data
    Data --> DB[(PostgreSQL)]
    Alembic[Alembic migrations] --> DB
```

## 2. Technology

| Part | Tool | Why |
|---|---|---|
| API | FastAPI | Checks input and creates API docs automatically |
| Models | Pydantic | Defines exactly what goes in and out |
| Database | PostgreSQL | Supports relations, constraints and indexes |
| Database driver | psycopg | Runs plain SQL with safe parameters |
| Migrations | Alembic | Saves every database change as a file |
| Tests | pytest | Runs all checks with one command |

## 3. Folders and files

| Path | Job |
|---|---|
| `app/main.py` | Starts the app; health, profile and employee endpoints |
| `app/holidays.py` | Holidays endpoint |
| `app/policies.py` | Policies, versions and idempotency |
| `app/security.py` | API keys and roles |
| `app/models.py` | Employee models |
| `app/data.py` | Database connection and employee queries |
| `migrations/versions/` | Database changes, in order |
| `tests/` | Automated tests |
| `docs/` | Documents; one folder for each week |

## 4. Request flow

```mermaid
sequenceDiagram
    participant C as Caller
    participant S as security.py
    participant E as Endpoint
    participant D as PostgreSQL
    C->>S: Request with X-API-Key
    alt Missing or wrong key
        S-->>C: 401
    else Reader tries to change data
        S-->>C: 403
    else Allowed
        S->>E: Continue
        E->>D: SQL with parameters
        D-->>E: Rows
        E-->>C: 200 and JSON
    end
```

## 5. Endpoints

| Method | Path | Who | Purpose |
|---|---|---|---|
| GET | `/health` | Everyone | Check that the API is running |
| GET | `/me/profile` | Reader, admin | Profile with the manager's name |
| POST | `/employees` | Admin | Add an employee |
| PUT | `/employees/{employee_id}` | Admin | Update an employee |
| DELETE | `/employees/{employee_id}` | Admin | Delete an employee |
| GET | `/v1/holidays` | Reader, admin | Holidays by country, in pages |
| GET | `/v1/policies` | Reader, admin | Policies in force today, in pages |
| GET | `/v1/policies/{policy_code}/versions` | Reader, admin | All versions of one policy |
| POST | `/v1/policies` | Admin | Create a policy version |

## 6. Database

The full diagram is in [erd.md](erd.md).

| Table | Stores |
|---|---|
| `employees` | Employees, linked to a grade, a location and a manager |
| `grades` | Job levels |
| `locations` | Cities and countries |
| `holidays` | Public holidays for each country |
| `policies` | Every version of each policy |
| `idempotency_keys` | Keys already used to create a policy |

## 7. Security

- Every endpoint except `/health` needs a key in the `X-API-Key` header.
- The admin key can read and write. The read key can only read.
- Keys and the database password are in `.env`, which is not uploaded to GitHub.
- SQL uses parameters, which prevents SQL injection.
- The profile never returns the salary.

## 8. Errors and logs

| Code | Meaning |
|---|---|
| `401` | Missing or wrong API key |
| `403` | A reader tried to change data |
| `404` | Employee or policy not found |
| `409` | Already exists, or the employee still manages others |
| `422` | Wrong or missing input |
| `503` | Database unavailable |

Profile requests, employee changes and refused requests are logged. Keys and passwords are never logged.

## 9. Design decisions

| Decision | Reason | Downside |
|---|---|---|
| Plain SQL, no ORM | Queries are easy to see and measure | More SQL to write by hand |
| `limit` and `offset` pages | Simple to use | Slow for very far pages |
| Idempotency key for new policies | A repeated request creates nothing extra | One more table |
| Index on the manager column | Finding a manager's team is much faster | Slightly slower writes |
| API keys, not a login | Small and simple | The API can't tell which person is calling |

## 10. Known limits

- Anyone with a read key can open any employee's profile.
- The app connects to the database as a superuser.
- Each request opens a new database connection.

