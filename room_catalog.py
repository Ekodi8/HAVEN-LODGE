from datetime import date, datetime
from database import get_connection, init_db


def _parse_date(value: str | date) -> date:
    if isinstance(value, date):
        return value
    return datetime.strptime(value, "%Y-%m-%d").date()


def get_available_rooms(
    check_in: str | date | None = None,
    check_out: str | date | None = None,
    guests: int = 1,
    room_type: str | None = None,
) -> list[dict]:
    """
    Fetch available rooms with capacity, amenities, and nightly rates.
    If check_in and check_out are provided, excludes rooms with overlapping
    confirmed or checked_in reservations.
    """
    init_db()

    if guests < 1:
        raise ValueError("guests must be at least 1.")

    has_dates = check_in is not None or check_out is not None
    if has_dates:
        if check_in is None or check_out is None:
            raise ValueError("Both check_in and check_out must be provided together.")
        start = _parse_date(check_in)
        end = _parse_date(check_out)
        if end <= start:
            raise ValueError("check_out must be after check_in.")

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
            rt.amenities
        FROM rooms r
        JOIN room_types rt ON r.room_type_id = rt.id
        WHERE r.status != 'maintenance'
          AND rt.max_guests >= ?
    """
    params: list = [guests]

    if has_dates:
        query += """
          AND r.id NOT IN (
              SELECT res.room_id
              FROM reservations res
              WHERE res.status IN ('confirmed', 'checked_in')
                AND date(?) < date(res.check_out)
                AND date(?) > date(res.check_in)
          )
        """
        params.extend([start.isoformat(), end.isoformat()])

    if room_type and room_type.strip():
        query += " AND LOWER(rt.name) = LOWER(?)"
        params.append(room_type.strip())

    query += " ORDER BY rt.nightly_rate ASC, r.room_number ASC"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]