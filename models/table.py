from dataclasses import dataclass
from enum import StrEnum


class TableStatus(StrEnum):
    ACTIVE = "active"
    OCCUPPIED = "occuppied"
    RESERVED = "reserved"
    CLEANING = "cleaning"
    OUT_OF_ORDER = "out_of_order"


class TableLocation(StrEnum):
    MAIN_HALL = "main_hall"
    TERRACE = "terrace"
    VIP_ROOM = "vip_room"
    BAR_AREA = "bar_area"
    PRIVATE_ROOM = "private_room"


@dataclass(slots=True)
class Table:
    id: int
    table_number: int
    location: TableLocation
    status: TableStatus
    capacity: int
    has_window_view: bool
