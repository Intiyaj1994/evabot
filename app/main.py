import logging

import psycopg
from fastapi import FastAPI, Header, HTTPException

from app.data import add_employee, delete_employee, get_employee, update_employee
from app.models import EmployeeProfile, NewEmployee
from app.holidays import router as holidays_router
from app.policies import router as policies_router
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("evabot")

app = FastAPI(title="EVABOT API")
app.include_router(holidays_router)
app.include_router(policies_router)

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/me/profile", response_model=EmployeeProfile)
def my_profile(employee_id: str = Header(...)):
    logger.info("Profile requested for %s", employee_id)
    try:
        employee = get_employee(employee_id)
    except psycopg.OperationalError:
        logger.error("Database is not reachable")
        raise HTTPException(status_code=503, detail="Database unavailable")

    if employee is None:
        logger.warning("Employee %s not found", employee_id)
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@app.post("/employees")
def create(emp: NewEmployee):
    logger.info("Adding employee %s", emp.employee_id)
    try:
        add_employee(emp)
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Employee already exists")
    except psycopg.OperationalError:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"message": "Employee added"}


@app.put("/employees/{employee_id}")
def update(employee_id: str, emp: NewEmployee):
    logger.info("Updating employee %s", employee_id)
    try:
        changed = update_employee(employee_id, emp)
    except psycopg.OperationalError:
        raise HTTPException(status_code=503, detail="Database unavailable")
    if changed == 0:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"message": "Employee updated"}


@app.delete("/employees/{employee_id}")
def delete(employee_id: str):
    logger.info("Deleting employee %s", employee_id)
    try:
        deleted = delete_employee(employee_id)
    except psycopg.errors.ForeignKeyViolation:
        logger.warning("Employee %s still manages others", employee_id)
        raise HTTPException(status_code=409, detail="Employee still manages other employees")
    except psycopg.OperationalError:
        raise HTTPException(status_code=503, detail="Database unavailable")
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"message": "Employee deleted"}