# Week 1: Engineering baseline

## Goal
Create the EVABOT repository and a first working API with synthetic employee data.

## What was built

| Part | Details |
|---|---|
| Health check | `GET /health` shows that the API is running |
| Profile | `GET /me/profile` returns one employee |
| Employee changes | `POST`, `PUT` and `DELETE` on `/employees` |
| Database | One PostgreSQL table, `employees` |
| Models | Pydantic models for input and output |
| Settings | Database settings in `.env`, not in the code |

## Architecture in Week 1

```mermaid
flowchart LR
    Caller --> API[main.py] --> Data[data.py] --> DB[(employees table)]
```

## Errors handled

| Code | When |
|---|---|
| `404` | Employee not found |
| `409` | Employee already exists |
| `422` | Header or data is missing or wrong |
| `503` | Database is down |

## Security
- The salary is never returned in the profile.
- SQL uses parameters, which prevents SQL injection.

## Testing
9 tests passed. See the [test report](test-report.txt).

## Debugging
Three problems were found and fixed: a wrong folder, a missing environment variable, and a port already in use. See the [debugging log](debugging-log.md).

## Limits at the end of Week 1
- No access control
- Only one table