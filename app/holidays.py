from datetime import date

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.data import get_connection

router = APIRouter(prefix="/v1")


class Holiday(BaseModel):
    holiday_id: int
    country_code: str
    holiday_date: date
    name: str


class HolidayPage(BaseModel):
    items: list[Holiday]
    total: int
    limit: int
    offset: int


@router.get("/holidays", response_model=HolidayPage)
def list_holidays(
    country: str | None = Query(None, min_length=2, max_length=2),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """Return public holidays by date, for one country or for all."""
    where, params = "", []
    if country:
        where, params = "WHERE country_code = %s ", [country.upper()]
    with get_connection() as conn:
        total = conn.execute(
            f"SELECT count(*) AS total FROM holidays {where}", params
        ).fetchone()["total"]
        items = conn.execute(
            f"SELECT holiday_id, country_code, holiday_date, name FROM holidays {where}"
            "ORDER BY holiday_date, holiday_id LIMIT %s OFFSET %s",
            params + [limit, offset],
        ).fetchall()
    return {"items": items, "total": total, "limit": limit, "offset": offset}