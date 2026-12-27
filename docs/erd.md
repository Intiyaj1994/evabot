# EVABOT HR database: ERD

```mermaid
erDiagram
    grades |o--o{ employees : "grade of"
    locations |o--o{ employees : "location of"
    employees |o--o{ employees : "manages"
    policies |o--o{ idempotency_keys : "created with"

    employees {
        text employee_id PK
        text name
        text email
        text department
        text job_title
        int salary
        text gender
        text grade_id FK
        text location_id FK
        text manager_employee_id FK
    }
    grades {
        text grade_id PK
        text grade_name
        int grade_level
    }
    locations {
        text location_id PK
        text city
        text country_code
        text country_name
    }
    holidays {
        int holiday_id PK
        text country_code
        date holiday_date
        text name
    }
    policies {
        int policy_id PK
        text policy_code
        int version
        text title
        text body
        text country_code
        date effective_from
    }
    idempotency_keys {
        text idempotency_key PK
        text request_hash
        int policy_id FK
        timestamptz created_at
    }
```

`holidays` and `policies` use the same country codes as `locations`, but have no foreign key to it, because one country can have many locations.
