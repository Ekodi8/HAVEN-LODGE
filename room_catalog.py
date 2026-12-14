from datetime import date
from typing import Any, Optional
from database import get_connection


def _normalize_date(value: date | str) -> str:
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def get_available_rooms(
    check_in: date | str,
    check_out: date | str,
    guests: int = 1,
    room_type: Optional[str] = None,
) -> list[dict[str, Any]]:
    check_in_str = _normalize_date(check_in)
    check_out_str = _normalize_date(check_out)

    if check_out_str <= check_in_str:
        raise ValueError("check_out must be after check_in")
    if guests < 1:
        raise ValueError("guests must be at least 1")

    query = """
        SELECT
            r.id AS room_id,
            r.room_number,
            r.floor,
            r.status AS room_status,
            rt.id AS room_type_id,
            rt.name AS room_type,
            rt.nightly_rate,
            rt.max_guests,
            rt.amenities,
            rt.photo_url
        FROM rooms r
        JOIN room_types rt ON r.room_type_id = rt.id
        WHERE r.status = 'available'
          AND rt.max_guests >= ?
          AND NOT EXISTS (
              SELECT 1
              FROM reservations res
              WHERE res.room_id = r.id
                AND res.status != 'cancelled'
                AND res.check_in < ?
                AND res.check_out > ?
          )
    """
    params: list[Any] = [guests, check_out_str, check_in_str]

    if room_type and room_type != "All":
        query += " AND rt.name = ?"
        params.append(room_type)

    query += " ORDER BY rt.nightly_rate ASC, r.room_number ASC"

    conn = get_connection()
    try:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()