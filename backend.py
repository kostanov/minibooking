from __future__ import annotations

from dataclasses import asdict
from datetime import date, datetime, time
from typing import Any

from models import Booking, Table, User
from unidb import PostgreSQLDatabase

_TABLE_SCHEMA: dict[str, dict[str, str]] = {
    "users": {
        "id": "BIGSERIAL PRIMARY KEY",
        "first_name": "VARCHAR(100) NOT NULL",
        "last_name": "VARCHAR(100) NOT NULL",
        "phone": "VARCHAR(30) NOT NULL UNIQUE",
        "email": "VARCHAR(255) NOT NULL UNIQUE",
        "password": "VARCHAR(255) NOT NULL",
        "role": "VARCHAR(30) NOT NULL",
        "status": "VARCHAR(30) NOT NULL",
    },
    "tables": {
        "id": "BIGSERIAL PRIMARY KEY",
        "table_number": "INTEGER NOT NULL UNIQUE",
        "location": "VARCHAR(30) NOT NULL",
        "status": "VARCHAR(30) NOT NULL",
        "capacity": "INTEGER NOT NULL CHECK (capacity > 0)",
        "has_window_view": "BOOLEAN NOT NULL DEFAULT FALSE",
    },
    "bookings": {
        "id": "BIGSERIAL PRIMARY KEY",
        "user_id": "BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE",
        "table_id": "BIGINT NOT NULL REFERENCES tables(id) ON DELETE CASCADE",
        "booking_date": "DATE NOT NULL",
        "start_time": "TIME NOT NULL",
        "end_time": "TIME NOT NULL",
        "guest_count": "INTEGER NOT NULL CHECK (guest_count > 0)",
        "created_at": "TIMESTAMP NOT NULL DEFAULT NOW()",
        "updated_at": "TIMESTAMP NOT NULL DEFAULT NOW()",
    },
}


class Data:
    """Синглтон-сервис для работы с моделями в PostgreSQL."""

    _instance: Data | None = None

    def __new__(cls, dsn: str = "env:POSTGRES_DSN") -> Data:
        """
        Создает или возвращает единственный экземпляр сервиса.

        Args:
            dsn: DSN PostgreSQL или ссылка на переменную окружения вида "env:VAR".

        Returns:
            Data: Экземпляр синглтона Data.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, dsn: str = "env:POSTGRES_DSN") -> None:
        """
        Инициализирует подключение к PostgreSQL один раз.

        Args:
            dsn: DSN PostgreSQL или ссылка на переменную окружения вида "env:VAR".

        Returns:
            None: Метод ничего не возвращает.
        """
        if hasattr(self, "_initialized") and self._initialized:
            return
        self.db = PostgreSQLDatabase(dsn)
        self.ensure_schema()
        self._initialized = True

    def close(self) -> None:
        """
        Закрывает соединение с базой данных.

        Args:
            None.

        Returns:
            None: Метод ничего не возвращает.
        """
        self.db.disconnect()
        self._initialized = False

    @staticmethod
    def _column_definition_for_alter(definition: str) -> str:
        """
        Преобразует определение столбца из CREATE TABLE для использования в ADD COLUMN.

        Args:
            definition: Фрагмент SQL-описания столбца.

        Returns:
            str: Описание столбца для ALTER TABLE ADD COLUMN.
        """
        cleaned = definition.replace(" PRIMARY KEY", " ").replace("PRIMARY KEY", " ")
        return " ".join(cleaned.split())

    def ensure_schema(self) -> None:
        """
        Проверяет наличие таблиц и ожидаемых столбцов; при отсутствии создает или дополняет схему.

        Args:
            None.

        Returns:
            None: Метод ничего не возвращает.
        """
        for table_name, columns in _TABLE_SCHEMA.items():
            if not self.db.table_exists(table_name):
                self.db.create_table(table_name, columns)
                continue

            existing = {row["column_name"] for row in self.db.get_table_info(table_name)}
            for col_name, col_def in columns.items():
                if col_name in existing:
                    continue
                alter_def = self._column_definition_for_alter(col_def)
                query = f'ALTER TABLE {table_name} ADD COLUMN IF NOT EXISTS {col_name} {alter_def}'
                self.db.execute(query)
            self.db.commit()

    def create_tables(self) -> None:
        """
        Создает таблицы users, tables и bookings, если они не существуют.

        Args:
            None.

        Returns:
            None: Метод ничего не возвращает.
        """
        for table_name, columns in _TABLE_SCHEMA.items():
            self.db.create_table(table_name, columns)

    def add_user(self, user: User) -> int:
        """
        Добавляет пользователя в таблицу users.

        Args:
            user: Модель пользователя для вставки.

        Returns:
            int: Идентификатор созданной записи.
        """
        data = asdict(user)
        data.pop("id", None)
        data["role"] = str(user.role)
        data["status"] = str(user.status)
        return self.db.insert("users", data)

    def update_user(self, user_id: int, updates: dict[str, Any]) -> int:
        """
        Обновляет данные пользователя по идентификатору.

        Args:
            user_id: Идентификатор пользователя.
            updates: Поля и новые значения для обновления.

        Returns:
            int: Количество обновленных строк.
        """
        return self.db.update("users", updates, "id = %s", (user_id,))

    def delete_user(self, user_id: int) -> int:
        """
        Удаляет пользователя по идентификатору.

        Args:
            user_id: Идентификатор пользователя.

        Returns:
            int: Количество удаленных строк.
        """
        return self.db.delete("users", "id = %s", (user_id,))

    def get_user(self, user_id: int) -> dict[str, Any] | None:
        """
        Возвращает пользователя по идентификатору.

        Args:
            user_id: Идентификатор пользователя.

        Returns:
            dict[str, Any] | None: Данные пользователя или None.
        """
        return self.db.fetch_one("users", where="id = %s", params=(user_id,))

    def get_users(self) -> list[dict[str, Any]]:
        """
        Возвращает список всех пользователей.

        Args:
            None.

        Returns:
            list[dict[str, Any]]: Список пользователей.
        """
        return self.db.fetch_all("users", order_by="id")

    def add_table(self, table: Table) -> int:
        """
        Добавляет столик в таблицу tables.

        Args:
            table: Модель столика для вставки.

        Returns:
            int: Идентификатор созданной записи.
        """
        data = asdict(table)
        data.pop("id", None)
        data["location"] = str(table.location)
        data["status"] = str(table.status)
        return self.db.insert("tables", data)

    def update_table(self, table_id: int, updates: dict[str, Any]) -> int:
        """
        Обновляет данные столика по идентификатору.

        Args:
            table_id: Идентификатор столика.
            updates: Поля и новые значения для обновления.

        Returns:
            int: Количество обновленных строк.
        """
        return self.db.update("tables", updates, "id = %s", (table_id,))

    def delete_table(self, table_id: int) -> int:
        """
        Удаляет столик по идентификатору.

        Args:
            table_id: Идентификатор столика.

        Returns:
            int: Количество удаленных строк.
        """
        return self.db.delete("tables", "id = %s", (table_id,))

    def get_table(self, table_id: int) -> dict[str, Any] | None:
        """
        Возвращает столик по идентификатору.

        Args:
            table_id: Идентификатор столика.

        Returns:
            dict[str, Any] | None: Данные столика или None.
        """
        return self.db.fetch_one("tables", where="id = %s", params=(table_id,))

    def get_tables(self) -> list[dict[str, Any]]:
        """
        Возвращает список всех столиков.

        Args:
            None.

        Returns:
            list[dict[str, Any]]: Список столиков.
        """
        return self.db.fetch_all("tables", order_by="table_number")

    def add_booking(self, booking: Booking) -> int:
        """
        Добавляет бронирование после проверки пересечений.

        Args:
            booking: Модель бронирования для вставки.

        Returns:
            int: Идентификатор созданной записи.
        """
        if not self.check_table_availability(
            table_id=booking.table_id,
            booking_date=booking.booking_date,
            start_time=booking.start_time,
            end_time=booking.end_time,
        ):
            msg = "Стол забронирован или недоступен для бронирования"
            raise ValueError(msg)

        data = asdict(booking)
        data.pop("id", None)
        data.pop("created_at", None)
        data.pop("updated_at", None)
        return self.db.insert("bookings", data)

    def update_booking(self, booking_id: int, updates: dict[str, Any]) -> int:
        """
        Обновляет данные бронирования по идентификатору.

        Args:
            booking_id: Идентификатор бронирования.
            updates: Поля и новые значения для обновления.

        Returns:
            int: Количество обновленных строк.
        """
        payload = dict(updates)
        payload.pop("created_at", None)
        payload["updated_at"] = datetime.now()
        return self.db.update("bookings", payload, "id = %s", (booking_id,))

    def delete_booking(self, booking_id: int) -> int:
        """
        Удаляет бронирование по идентификатору.

        Args:
            booking_id: Идентификатор бронирования.

        Returns:
            int: Количество удаленных строк.
        """
        return self.db.delete("bookings", "id = %s", (booking_id,))

    def get_booking(self, booking_id: int) -> dict[str, Any] | None:
        """
        Возвращает бронирование по идентификатору.

        Args:
            booking_id: Идентификатор бронирования.

        Returns:
            dict[str, Any] | None: Данные бронирования или None.
        """
        return self.db.fetch_one("bookings", where="id = %s", params=(booking_id,))

    def get_bookings(self) -> list[dict[str, Any]]:
        """
        Возвращает список всех бронирований.

        Args:
            None.

        Returns:
            list[dict[str, Any]]: Список бронирований.
        """
        return self.db.fetch_all("bookings", order_by="booking_date, start_time")

    def check_table_availability(
        self,
        table_id: int,
        booking_date: date,
        start_time: time,
        end_time: time,
        exclude_booking_id: int | None = None,
    ) -> bool:
        """
        Проверяет отсутствие пересекающихся бронирований для одного столика.

        Args:
            table_id: Идентификатор столика.
            booking_date: Дата бронирования.
            start_time: Время начала интервала.
            end_time: Время окончания интервала.
            exclude_booking_id: Идентификатор бронирования, которое нужно исключить.

        Returns:
            bool: True, если столик свободен в интервале, иначе False.
        """
        if start_time >= end_time:
            msg = "Время начала бронирования должно быть меньше времени окончания."
            raise ValueError(msg)

        where = (
            "table_id = %s AND booking_date = %s "
            "AND NOT (end_time <= %s OR start_time >= %s)"
        )
        params: tuple[Any, ...] = (table_id, booking_date, start_time, end_time)

        if exclude_booking_id is not None:
            where += " AND id <> %s"
            params = (*params, exclude_booking_id)

        conflicts = self.db.count("bookings", where=where, params=params)
        return conflicts == 0

    def touch_booking_updated_at(self, booking_id: int) -> int:
        """
        Обновляет поле updated_at для бронирования на текущее время.

        Args:
            booking_id: Идентификатор бронирования.

        Returns:
            int: Количество обновленных строк.
        """
        return self.update_booking(booking_id, {"updated_at": datetime.now()})
