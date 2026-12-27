from pydantic import BaseModel


class EmployeeProfile(BaseModel):
    employee_id: str
    name: str
    email: str
    department: str
    job_title: str
    manager_name: str | None = None

class NewEmployee(BaseModel):
    employee_id: str
    name: str
    email: str
    department: str
    job_title: str
    salary: float