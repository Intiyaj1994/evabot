import hashlib
import logging
from datetime import date

import psycopg
from fastapi import APIRouter, Header, HTTPException, Query, Response
from pydantic import BaseModel, Field

from app.data import get_connection

logger = logging.getLogger("evabot")
router = APIRouter(prefix="/v1")

COLUMNS = "policy_id, policy_code, version, title, body, country_code, effective_from"


class Policy(BaseModel):
    policy_id: int
    policy_code: str
    version: int
    title: str
    body: str
    country_code: str | None
    effective_from: date


class PolicyPage(BaseModel):
    items: list[Policy]
    total: int
    limit: int
    offset: int


@router.get("/policies", response_model=PolicyPage)
def list_policies(
    country: str | None = Query(None, min_length=2, max_length=2),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """Return the version of each policy that is in force today."""
    where, params = "WHERE effective_from <= CURRENT_DATE ", []
    if country:
        where += "AND (country_code IS NULL OR country_code = %s) "
        params = [country.upper()]
    current = (
        f"SELECT DISTINCT ON (policy_code) {COLUMNS} FROM policies {where}"
        "ORDER BY policy_code, version DESC"
    )
    try:
        with get_connection() as conn:
            total = conn.execute(
                f"SELECT count(*) AS total FROM ({current}) AS c", params
            ).fetchone()["total"]
            items = conn.execute(
                f"SELECT * FROM ({current}) AS c ORDER BY policy_code LIMIT %s OFFSET %s",
                params + [limit, offset],
            ).fetchall()
    except psycopg.OperationalError:
        logger.error("Database is not reachable")
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/policies/{policy_code}/versions", response_model=list[Policy])
def list_policy_versions(policy_code: str):
    """Return every saved version of one policy, newest first."""
    try:
        with get_connection() as conn:
            rows = conn.execute(
                f"SELECT {COLUMNS} FROM policies WHERE policy_code = %s ORDER BY version DESC",
                (policy_code.upper(),),
            ).fetchall()
    except psycopg.OperationalError:
        logger.error("Database is not reachable")
        raise HTTPException(status_code=503, detail="Database unavailable")
    if not rows:
        raise HTTPException(status_code=404, detail="Policy not found")
    return rows


class NewPolicy(BaseModel):
    policy_code: str = Field(pattern=r"^[A-Z0-9-]{2,30}$")
    version: int = Field(ge=1)
    title: str = Field(min_length=1)
    body: str = Field(min_length=1)
    country_code: str | None = Field(default=None, pattern=r"^[A-Z]{2}$")
    effective_from: date


@router.post("/policies", response_model=Policy, status_code=201)
def create_policy(
    policy: NewPolicy,
    response: Response,
    idempotency_key: str = Header(..., min_length=8, max_length=200),
):
    """Create a policy version. Repeating the same key does not create a second one."""
    request_hash = hashlib.sha256(policy.model_dump_json().encode()).hexdigest()
    try:
        with get_connection() as conn:
            new_key = conn.execute(
                "INSERT INTO idempotency_keys (idempotency_key, request_hash) "
                "VALUES (%s, %s) ON CONFLICT DO NOTHING RETURNING idempotency_key",
                (idempotency_key, request_hash),
            ).fetchone()

            if new_key is None:
                saved = conn.execute(
                    "SELECT request_hash, policy_id FROM idempotency_keys "
                    "WHERE idempotency_key = %s",
                    (idempotency_key,),
                ).fetchone()
                if saved["request_hash"] != request_hash:
                    raise HTTPException(
                        status_code=422,
                        detail="Idempotency-Key already used for a different request",
                    )
                response.status_code = 200
                return conn.execute(
                    f"SELECT {COLUMNS} FROM policies WHERE policy_id = %s",
                    (saved["policy_id"],),
                ).fetchone()

            created = conn.execute(
                "INSERT INTO policies "
                "(policy_code, version, title, body, country_code, effective_from) "
                f"VALUES (%s, %s, %s, %s, %s, %s) RETURNING {COLUMNS}",
                (policy.policy_code, policy.version, policy.title, policy.body,
                 policy.country_code, policy.effective_from),
            ).fetchone()
            conn.execute(
                "UPDATE idempotency_keys SET policy_id = %s WHERE idempotency_key = %s",
                (created["policy_id"], idempotency_key),
            )
            return created
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="This policy version already exists")
    except psycopg.OperationalError:
        logger.error("Database is not reachable")
        raise HTTPException(status_code=503, detail="Database unavailable")
