from dataclasses import dataclass
from enum import StrEnum


class UserStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLOCKED = "blocked"
    DELETED = "deleted"


class UserRole(StrEnum):
    ADMIN = "admin"
    MANAGER = "manager"
    GUEST = "guest"


@dataclass(slots=True)
class User:
    id: int
    first_name: str
    last_name: str
    phone: str
    email: str
    password: str
    role: UserRole
    status: UserStatus
