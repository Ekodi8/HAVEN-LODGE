from database import get_connection, init_db

ROOM_TYPES = [
    {
        "name": "Standard Room",
        "description": "Comfortable room with a queen bed, en-suite bathroom, and workspace for up to two guests.",
        "nightly_rate": 85.00,
        "max_guests": 2,
        "amenities": "Free Wi-Fi, Queen Bed, En-suite Bathroom, Smart TV, Work Desk",
        "photo_url": "assets/rooms/standard.jpeg",
    },
    {
        "name": "Deluxe Garden Room",
        "description": "Spacious garden-facing room with a king bed, balcony, and lounge seating.",
        "nightly_rate": 135.00,
        "max_guests": 3,
        "amenities": "Free Wi-Fi, King Bed, Private Balcony, Mini Fridge, Coffee Maker, Lounge Seating",
        "photo_url": "assets/rooms/deluxe.jpeg",
    },
    {
        "name": "Executive Suite",
        "description": "Generous suite with a separate living and dining area, king bed, and extra comfort features.",
        "nightly_rate": 210.00,
        "max_guests": 4,
        "amenities": "Free Wi-Fi, King Bed, Separate Living Area, Dining Space, Bathtub, Espresso Machine",
        "photo_url": "assets/rooms/suite.jpeg",
    },
]

ROOMS = [
    {"room_number": "101", "room_type": "Standard Room", "floor": 1, "status": "available"},
    {"room_number": "102", "room_type": "Standard Room", "floor": 1, "status": "available"},
    {"room_number": "103", "room_type": "Standard Room", "floor": 1, "status": "available"},
    {"room_number": "201", "room_type": "Deluxe Garden Room", "floor": 2, "status": "available"},
    {"room_number": "202", "room_type": "Deluxe Garden Room", "floor": 2, "status": "available"},
    {"room_number": "203", "room_type": "Deluxe Garden Room", "floor": 2, "status": "available"},
    {"room_number": "301", "room_type": "Executive Suite", "floor": 3, "status": "available"},
    {"room_number": "302", "room_type": "Executive Suite", "floor": 3, "status": "available"},
]


def seed_data() -> None:
    init_db()
    conn = get_connection()
    try:
        for rt in ROOM_TYPES:
            conn.execute(
                """
                INSERT INTO room_types (
                    name, description, nightly_rate, max_guests, amenities, photo_url
                )
                VALUES (
                    :name, :description, :nightly_rate, :max_guests, :amenities, :photo_url
                )
                ON CONFLICT(name) DO UPDATE SET
                    description = excluded.description,
                    nightly_rate = excluded.nightly_rate,
                    max_guests = excluded.max_guests,
                    amenities = excluded.amenities,
                    photo_url = excluded.photo_url
                """,
                rt,
            )
            conn.execute(
                "UPDATE room_types SET photo_url = ? WHERE name = ?",
                (rt["photo_url"], rt["name"]),
            )

        type_rows = conn.execute("SELECT id, name FROM room_types").fetchall()
        type_map = {row["name"]: row["id"] for row in type_rows}

        for room in ROOMS:
            room_type_id = type_map.get(room["room_type"])
            if room_type_id is not None:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO rooms (room_number, room_type_id, floor, status)
                    VALUES (?, ?, ?, ?)
                    """,
                    (room["room_number"], room_type_id, room["floor"], room["status"]),
                )

        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    seed_data()
    print("Haven Lodge seed data is up to date.")