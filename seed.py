from database import get_connection, init_db


def seed_data() -> None:
    init_db()

    room_types = [
        (
            "Standard Room",
            "Cozy room with queen bed, workspace, and en-suite shower.",
            6500.00,
            2,
            "Wi-Fi, Queen Bed, Hot Shower, Tea/Coffee Maker",
        ),
        (
            "Deluxe Garden Room",
            "Spacious room overlooking the Haven Lodge gardens with balcony.",
            9500.00,
            3,
            "Wi-Fi, King Bed, Private Balcony, Mini Fridge, Smart TV",
        ),
        (
            "Executive Suite",
            "Two-room suite with lounge area, king bed, and complimentary breakfast.",
            15000.00,
            4,
            "Wi-Fi, King Bed, Lounge, Breakfast Included, Bathtub, Workspace",
        ),
    ]

    with get_connection() as conn:
        conn.executemany(
            """
            INSERT OR IGNORE INTO room_types (name, description, nightly_rate, max_guests, amenities)
            VALUES (?, ?, ?, ?, ?)
            """,
            room_types,
        )

        type_lookup = {
            row["name"]: row["id"]
            for row in conn.execute("SELECT id, name FROM room_types").fetchall()
        }

        rooms = [
            ("101", type_lookup["Standard Room"], 1, "available"),
            ("102", type_lookup["Standard Room"], 1, "available"),
            ("103", type_lookup["Standard Room"], 1, "available"),
            ("104", type_lookup["Standard Room"], 1, "maintenance"),
            ("201", type_lookup["Deluxe Garden Room"], 2, "available"),
            ("202", type_lookup["Deluxe Garden Room"], 2, "available"),
            ("203", type_lookup["Deluxe Garden Room"], 2, "available"),
            ("301", type_lookup["Executive Suite"], 3, "available"),
            ("302", type_lookup["Executive Suite"], 3, "available"),
        ]

        conn.executemany(
            """
            INSERT OR IGNORE INTO rooms (room_number, room_type_id, floor, status)
            VALUES (?, ?, ?, ?)
            """,
            rooms,
        )

        rows = conn.execute(
            """
            SELECT r.room_number, rt.name AS room_type, rt.nightly_rate, rt.max_guests, r.status
            FROM rooms r
            JOIN room_types rt ON r.room_type_id = rt.id
            ORDER BY r.room_number
            """
        ).fetchall()

        print("Seeded Haven Lodge Rooms:")
        for row in rows:
            print(
                f"  Room {row['room_number']} | {row['room_type']} | "
                f"KES {row['nightly_rate']:,.0f}/night | Max {row['max_guests']} guests | {row['status']}"
            )


if __name__ == "__main__":
    seed_data()