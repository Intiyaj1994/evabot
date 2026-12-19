from pydantic import BaseModel


class EmployeeProfile(BaseModel):
    employee_id: str
    name: str
    email: str
    department: str
    job_title: str


class NewEmployee(BaseModel):
    employee_id: str
    name: str
    email: str
    department: str
    job_title: str
    salary: float