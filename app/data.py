import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()


def get_connection():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5,
        row_factory=dict_row,
    )


def get_employee(employee_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT e.employee_id, e.name, e.email, e.department, e.job_title, "
            "m.name AS manager_name "
            "FROM employees e "
            "LEFT JOIN employees m ON m.employee_id = e.manager_employee_id "
            "WHERE e.employee_id = %s",
            (employee_id,),
        ).fetchone()


def add_employee(emp):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO employees (employee_id, name, email, department, job_title, salary) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (emp.employee_id, emp.name, emp.email, emp.department, emp.job_title, emp.salary),
        )


def update_employee(employee_id, emp):
    with get_connection() as conn:
        result = conn.execute(
            "UPDATE employees SET name = %s, email = %s, department = %s, "
            "job_title = %s, salary = %s WHERE employee_id = %s",
            (emp.name, emp.email, emp.department, emp.job_title, emp.salary, employee_id),
        )
        return result.rowcount


def delete_employee(employee_id):
    with get_connection() as conn:
        result = conn.execute("DELETE FROM employees WHERE employee_id = %s", (employee_id,))
        return result.rowcount