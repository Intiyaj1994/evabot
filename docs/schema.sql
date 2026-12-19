CREATE TABLE employees (
    employee_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    department TEXT NOT NULL,
    job_title TEXT NOT NULL,
    salary INTEGER
);

INSERT INTO employees VALUES
('E001', 'Asha Rao', 'asha.rao@example.com', 'Finance', 'Analyst', 55000),
('E002', 'Ravi Kumar', 'ravi.kumar@example.com', 'IT', 'Developer', 62000);
