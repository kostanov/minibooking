from dataclasses import dataclass
from datetime import date, datetime, time


@dataclass(slots=True)
class Booking:
    id: int
    user_id: int
    table_id: int
    booking_date: date
    start_time: time
    end_time: time
    guest_count: int
    created_at: datetime
    updated_at: datetime
