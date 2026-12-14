from seed import seed_data
from room_catalog import get_available_rooms

if __name__ == "__main__":
    seed_data()

    rooms = get_available_rooms(
        check_in="2026-12-20",
        check_out="2026-12-23",
        guests=2,
    )
    print(f"Found {len(rooms)} available rooms:")
    for room in rooms:
        print(
            f"- Room {room['room_number']} ({room['room_type']}) | "
            f"${room['nightly_rate']}/night | Max {room['max_guests']} guests | "
            f"Amenities: {room['amenities']}"
        )