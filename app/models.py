from typing import Annotated

from pydantic import BaseModel, EmailStr, Field

MAX_SALARY = 10_000_000

# Only letters, numbers and "-", so an ID can't add fake lines to the logs.
EmployeeId = Annotated[str, Field(pattern=r"^[A-Za-z0-9-]{1,20}$")]


class EmployeeProfile(BaseModel):
    employee_id: str
    name: str
    email: str
    department: str
    job_title: str
    manager_name: str | None = None


class EmployeeUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    department: str = Field(min_length=1, max_length=100)
    job_title: str = Field(min_length=1, max_length=100)
    salary: int = Field(ge=0, le=MAX_SALARY)


class NewEmployee(EmployeeUpdate):
    employee_id: EmployeeId