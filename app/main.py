import logging
from typing import Annotated

import psycopg
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse

from app.data import add_employee, delete_employee, get_employee, update_employee
from app.holidays import router as holidays_router
from app.models import EmployeeId, EmployeeProfile, EmployeeUpdate, NewEmployee
from app.policies import router as policies_router
from app.security import ADMIN_ONLY, CAN_READ

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("evabot")

app = FastAPI(title="EVABOT API")
app.include_router(holidays_router, dependencies=CAN_READ)
app.include_router(policies_router, dependencies=CAN_READ)


# These two handlers work for every endpoint, so endpoints don't repeat this code.


@app.exception_handler(psycopg.OperationalError)
def database_unavailable(request, error):
    logger.error("Database error: %s", error)
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


@app.exception_handler(psycopg.DataError)
def value_not_accepted(request, error):
    """For example, a number that is too big for its column."""
    logger.warning("The database refused a value: %s", type(error).__name__)
    return JSONResponse(status_code=422, content={"detail": "A value is not valid"})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/me/profile", response_model=EmployeeProfile, dependencies=CAN_READ)
def my_profile(employee_id: Annotated[EmployeeId, Header()]):
    logger.info("Profile requested for %s", employee_id)
    employee = get_employee(employee_id)
    if employee is None:
        logger.warning("Employee %s not found", employee_id)
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@app.post("/employees", dependencies=ADMIN_ONLY)
def create(emp: NewEmployee):
    try:
        add_employee(emp)
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Employee already exists") from None
    logger.info("Employee %s added", emp.employee_id)
    return {"message": "Employee added"}


@app.put("/employees/{employee_id}", dependencies=ADMIN_ONLY)
def update(employee_id: EmployeeId, emp: EmployeeUpdate):
    if update_employee(employee_id, emp) == 0:
        raise HTTPException(status_code=404, detail="Employee not found")
    logger.info("Employee %s updated", employee_id)
    return {"message": "Employee updated"}


@app.delete("/employees/{employee_id}", dependencies=ADMIN_ONLY)
def delete(employee_id: EmployeeId):
    try:
        deleted = delete_employee(employee_id)
    except psycopg.errors.ForeignKeyViolation:
        logger.warning("Employee %s still manages others", employee_id)
        raise HTTPException(
            status_code=409, detail="Employee still manages other employees"
        ) from None
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Employee not found")
    logger.info("Employee %s deleted", employee_id)
    return {"message": "Employee deleted"}