from datetime import date, timedelta
from pathlib import Path
import streamlit as st

from database import init_db
from room_catalog import get_available_rooms
from seed import seed_data

st.set_page_config(page_title="Haven Lodge — Room Catalog", layout="wide")

init_db()
seed_data()

GALLERY_BY_TYPE = {
    "Standard Room": [
        "assets/rooms/standard.jpeg",
        "assets/rooms/standard2.jpeg",
        "assets/rooms/standard3.jpeg",
    ],
    "Deluxe Garden Room": [
        "assets/rooms/deluxe.jpeg",
        "assets/rooms/deluxe2.jpeg",
        "assets/rooms/deluxe3.jpeg",
    ],
    "Executive Suite": [
        "assets/rooms/suite.jpeg",
        "assets/rooms/suite2.jpeg",
    ],
}

st.title("Haven Lodge — Room Catalog")
st.caption("Browse available rooms with photos, capacity, amenities, and nightly rates.")

col1, col2, col3, col4 = st.columns(4)
with col1:
    check_in = st.date_input("Check-in", value=date.today() + timedelta(days=1))
with col2:
    check_out = st.date_input("Check-out", value=date.today() + timedelta(days=3))
with col3:
    guests = st.number_input("Guests", min_value=1, max_value=10, value=2, step=1)
with col4:
    room_type_filter = st.selectbox(
        "Room Type",
        options=["All", "Standard Room", "Deluxe Garden Room", "Executive Suite"],
    )

if check_out <= check_in:
    st.error("Check-out date must be after check-in date.")
    st.stop()

nights = (check_out - check_in).days
selected_type = None if room_type_filter == "All" else room_type_filter

rooms = get_available_rooms(
    check_in=check_in,
    check_out=check_out,
    guests=int(guests),
    room_type=selected_type,
)

st.subheader(f"{len(rooms)} Available Room(s) for {nights} Night(s)")

if not rooms:
    st.info("No rooms match your selected dates, capacity, or room type.")
else:
    type_counters: dict[str, int] = {}

    for room in rooms:
        rt_name = room["room_type"]
        gallery = GALLERY_BY_TYPE.get(rt_name, [])
        idx_for_type = type_counters.get(rt_name, 0)
        type_counters[rt_name] = idx_for_type + 1

        if gallery:
            primary_photo = gallery[idx_for_type % len(gallery)]
        else:
            primary_photo = room.get("photo_url")

        extra_photos = [p for p in gallery if p != primary_photo]

        with st.container(border=True):
            img_col, info_col = st.columns([1.1, 1.9])

            with img_col:
                if primary_photo and Path(primary_photo).exists():
                    st.image(primary_photo, use_container_width=True)
                else:
                    st.warning("Room photo not found.")

                if extra_photos:
                    with st.expander("More Angles"):
                        sub_cols = st.columns(len(extra_photos))
                        for idx, path_str in enumerate(extra_photos):
                            with sub_cols[idx]:
                                if Path(path_str).exists():
                                    st.image(path_str, use_container_width=True)

            with info_col:
                st.markdown(f"### Room {room['room_number']} — {rt_name}")
                m1, m2, m3 = st.columns(3)
                m1.metric("Nightly Rate", f"${float(room['nightly_rate']):.2f}")
                m2.metric("Capacity", f"Up to {room['max_guests']} Guests")
                m3.metric(
                    f"Total ({nights}n)",
                    f"${nights * float(room['nightly_rate']):.2f}",
                )

                st.write(f"**Amenities:** {room['amenities']}")
                st.caption(f"Floor {room['floor']}")

                if st.button("Select Room", key=f"select_{room['room_id']}"):
                    st.session_state["selected_room"] = room
                    st.success(
                        f"Selected Room {room['room_number']} ({rt_name}) "
                        f"for {nights} night(s) ({check_in} to {check_out})."
                    )