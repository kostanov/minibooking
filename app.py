from __future__ import annotations

import tkinter as tk
from datetime import date, datetime, time
from tkinter import messagebox, ttk

from backend import Data
from models.booking import Booking
from models.table import Table, TableLocation, TableStatus
from models.user import User, UserRole, UserStatus


class BookingApp:
    """Графический интерфейс для системы бронирования."""

    COLUMN_TITLES_RU = {
        "result": "Результат",
        "first_name": "Имя",
        "last_name": "Фамилия",
        "phone": "Телефон",
        "email": "Email",
        "password": "Пароль",
        "role": "Роль",
        "status": "Статус",
        "table_number": "Номер столика",
        "location": "Расположение",
        "capacity": "Вместимость",
        "has_window_view": "У окна",
        "user_id": "Пользователь",
        "table_id": "Стол",
        "booking_date": "Дата",
        "start_time": "Начало",
        "end_time": "Конец",
        "guest_count": "Гостей",
        "created_at": "Создано",
        "updated_at": "Обновлено",
    }
    USER_ROLE_RU = {
        UserRole.ADMIN.value: "Администратор",
        UserRole.MANAGER.value: "Менеджер",
        UserRole.GUEST.value: "Гость",
    }
    USER_STATUS_RU = {
        UserStatus.ACTIVE.value: "Активен",
        UserStatus.INACTIVE.value: "Неактивен",
        UserStatus.BLOCKED.value: "Заблокирован",
        UserStatus.DELETED.value: "Удален",
    }
    TABLE_STATUS_RU = {
        TableStatus.ACTIVE.value: "Активен",
        TableStatus.OCCUPPIED.value: "Занят",
        TableStatus.RESERVED.value: "Зарезервирован",
        TableStatus.CLEANING.value: "Уборка",
        TableStatus.OUT_OF_ORDER.value: "Неисправен",
    }
    TABLE_LOCATION_RU = {
        TableLocation.MAIN_HALL.value: "Основной зал",
        TableLocation.TERRACE.value: "Терраса",
        TableLocation.VIP_ROOM.value: "VIP-зал",
        TableLocation.BAR_AREA.value: "Барная зона",
        TableLocation.PRIVATE_ROOM.value: "Приватная комната",
    }
    ROLE_RU_TO_EN = {v: k for k, v in USER_ROLE_RU.items()}
    USER_STATUS_RU_TO_EN = {v: k for k, v in USER_STATUS_RU.items()}
    TABLE_STATUS_RU_TO_EN = {v: k for k, v in TABLE_STATUS_RU.items()}
    TABLE_LOCATION_RU_TO_EN = {v: k for k, v in TABLE_LOCATION_RU.items()}

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("MiniBooking")
        self.root.geometry("980x760")
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.data = Data()
        self.hidden_columns_by_widget: dict[int, set[str]] = {}
        self.user_label_to_id: dict[str, int] = {}
        self.user_id_to_label: dict[int, str] = {}
        self.user_id_to_full_name: dict[int, str] = {}
        self.table_label_to_id: dict[str, int] = {}
        self.table_id_to_label: dict[int, str] = {}
        self.table_id_to_number: dict[int, str] = {}
        self._build_ui()

    def _build_ui(self) -> None:
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        self._build_users_tab()
        self._build_tables_tab()
        self._build_bookings_tab()
        self._refresh_all_tables()

    def _build_users_tab(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Пользователи")

        form = ttk.LabelFrame(tab, text="Данные пользователя")
        form.pack(fill="x", padx=10, pady=10)

        self.user_first_name_var = tk.StringVar()
        self.user_last_name_var = tk.StringVar()
        self.user_phone_var = tk.StringVar()
        self.user_email_var = tk.StringVar()
        self.user_password_var = tk.StringVar()
        self.user_role_var = tk.StringVar(value=self.USER_ROLE_RU[UserRole.GUEST.value])
        self.user_status_var = tk.StringVar(value=self.USER_STATUS_RU[UserStatus.ACTIVE.value])

        self._add_entry(form, "Имя", self.user_first_name_var, 0, 0)
        self._add_entry(form, "Фамилия", self.user_last_name_var, 0, 1)
        self._add_entry(form, "Телефон", self.user_phone_var, 1, 0)
        self._add_entry(form, "Email", self.user_email_var, 1, 1)
        self._add_entry(form, "Пароль", self.user_password_var, 2, 0, show="*")
        self._add_combobox(
            form,
            "Роль",
            self.user_role_var,
            list(self.USER_ROLE_RU.values()),
            2,
            1,
        )
        self._add_combobox(
            form,
            "Статус",
            self.user_status_var,
            list(self.USER_STATUS_RU.values()),
            3,
            0,
        )

        actions = ttk.Frame(tab)
        actions.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(actions, text="Добавить", command=self._add_user).pack(side="left", padx=5)
        ttk.Button(actions, text="Изменить", command=self._update_user).pack(side="left", padx=5)
        ttk.Button(actions, text="Удалить", command=self._delete_user).pack(side="left", padx=5)
        ttk.Button(actions, text="Обновить", command=self._refresh_users).pack(side="left", padx=5)

        self.users_output = self._make_output(tab)
        self.hidden_columns_by_widget[id(self.users_output)] = {"password"}
        self.users_output.bind("<<TreeviewSelect>>", self._on_user_selected)

    def _build_tables_tab(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Столики")

        form = ttk.LabelFrame(tab, text="Данные столика")
        form.pack(fill="x", padx=10, pady=10)

        self.table_number_var = tk.StringVar()
        self.table_capacity_var = tk.StringVar()
        self.table_location_var = tk.StringVar(value=self.TABLE_LOCATION_RU[TableLocation.MAIN_HALL.value])
        self.table_status_var = tk.StringVar(value=self.TABLE_STATUS_RU[TableStatus.ACTIVE.value])
        self.table_window_var = tk.BooleanVar(value=False)

        self._add_entry(form, "Номер столика", self.table_number_var, 0, 0)
        self._add_entry(form, "Вместимость", self.table_capacity_var, 0, 1)
        self._add_combobox(
            form,
            "Локация",
            self.table_location_var,
            list(self.TABLE_LOCATION_RU.values()),
            1,
            0,
        )
        self._add_combobox(
            form,
            "Статус",
            self.table_status_var,
            list(self.TABLE_STATUS_RU.values()),
            1,
            1,
        )

        ttk.Checkbutton(form, text="У окна", variable=self.table_window_var).grid(
            row=2, column=0, columnspan=4, sticky="w", padx=8, pady=4
        )

        actions = ttk.Frame(tab)
        actions.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(actions, text="Добавить", command=self._add_table).pack(side="left", padx=5)
        ttk.Button(actions, text="Изменить", command=self._update_table).pack(side="left", padx=5)
        ttk.Button(actions, text="Удалить", command=self._delete_table).pack(side="left", padx=5)
        ttk.Button(actions, text="Обновить", command=self._refresh_tables).pack(side="left", padx=5)

        self.tables_output = self._make_output(tab)
        self.tables_output.bind("<<TreeviewSelect>>", self._on_table_selected)

    def _build_bookings_tab(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Бронирования")

        form = ttk.LabelFrame(tab, text="Данные бронирования")
        form.pack(fill="x", padx=10, pady=10)

        self.booking_user_label_var = tk.StringVar()
        self.booking_table_label_var = tk.StringVar()
        self.booking_date_var = tk.StringVar()
        self.booking_start_var = tk.StringVar()
        self.booking_end_var = tk.StringVar()
        self.booking_guest_count_var = tk.StringVar()

        self.booking_user_box = self._add_combobox(
            form,
            "Пользователь",
            self.booking_user_label_var,
            [],
            0,
            0,
        )
        self.booking_table_box = self._add_combobox(
            form,
            "Стол",
            self.booking_table_label_var,
            [],
            0,
            1,
        )
        self._add_entry(form, "Дата (YYYY-MM-DD)", self.booking_date_var, 1, 0)
        self._add_entry(form, "Гостей", self.booking_guest_count_var, 1, 1)
        self._add_entry(form, "Начало (HH:MM)", self.booking_start_var, 2, 0)
        self._add_entry(form, "Конец (HH:MM)", self.booking_end_var, 2, 1)
        actions = ttk.Frame(tab)
        actions.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(actions, text="Добавить", command=self._add_booking).pack(side="left", padx=5)
        ttk.Button(actions, text="Изменить", command=self._update_booking).pack(side="left", padx=5)
        ttk.Button(actions, text="Удалить", command=self._delete_booking).pack(side="left", padx=5)
        ttk.Button(actions, text="Обновить", command=self._refresh_bookings).pack(side="left", padx=5)

        self.bookings_output = self._make_output(tab)
        self.hidden_columns_by_widget[id(self.bookings_output)] = {"created_at", "updated_at"}
        self.bookings_output.bind("<<TreeviewSelect>>", self._on_booking_selected)
        self._refresh_booking_lookup_values()

    @staticmethod
    def _add_entry(
        parent: ttk.LabelFrame,
        label: str,
        var: tk.StringVar,
        row: int,
        column: int,
        show: str | None = None,
    ) -> None:
        label_col = column * 2
        field_col = label_col + 1
        ttk.Label(parent, text=label).grid(row=row, column=label_col, sticky="w", padx=8, pady=4)
        entry = ttk.Entry(parent, textvariable=var, width=24, show=show)
        entry.grid(row=row, column=field_col, sticky="w", padx=(0, 12), pady=4)

    @staticmethod
    def _add_combobox(
        parent: ttk.LabelFrame,
        label: str,
        var: tk.StringVar,
        values: list[str],
        row: int,
        column: int,
    ) -> ttk.Combobox:
        label_col = column * 2
        field_col = label_col + 1
        ttk.Label(parent, text=label).grid(row=row, column=label_col, sticky="w", padx=8, pady=4)
        box = ttk.Combobox(parent, textvariable=var, values=values, width=21, state="readonly")
        box.grid(row=row, column=field_col, sticky="w", padx=(0, 12), pady=4)
        return box

    @staticmethod
    def _make_output(parent: ttk.Frame) -> ttk.Treeview:
        container = ttk.Frame(parent)
        container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        tree = ttk.Treeview(container, show="headings")
        y_scroll = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        x_scroll = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)
        return tree

    @staticmethod
    def _parse_date(value: str) -> date:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()

    @staticmethod
    def _parse_time(value: str) -> time:
        return datetime.strptime(value.strip(), "%H:%M").time()

    def _write_output(self, widget: ttk.Treeview, payload: object) -> None:
        for item in widget.get_children():
            widget.delete(item)

        if isinstance(payload, list):
            rows = [row if isinstance(row, dict) else {"result": row} for row in payload]
        elif isinstance(payload, dict):
            rows = [payload]
        elif payload is None:
            rows = [{"result": "Нет данных"}]
        else:
            rows = [{"result": payload}]

        source_rows = rows
        if widget is self.bookings_output:
            rows = [self._format_booking_row(row) for row in rows]
        hidden_columns = self.hidden_columns_by_widget.get(id(widget), set())
        rows = [
            {k: v for k, v in row.items() if k.lower() != "id" and k not in hidden_columns}
            for row in rows
        ]

        columns = list(rows[0].keys()) if rows else ["result"]
        if not columns:
            columns = ["result"]
            rows = [{"result": "Нет данных"}]
        widget["columns"] = columns

        for col in columns:
            widget.heading(col, text=self.COLUMN_TITLES_RU.get(col, col))
            if widget is self.bookings_output and col in {"table_id", "guest_count"}:
                widget.column(col, anchor="center", width=140, minwidth=100, stretch=True)
                continue
            is_numeric = all(self._is_numeric_like(row.get(col)) for row in rows)
            anchor = "e" if is_numeric else "center"
            widget.column(col, anchor=anchor, width=140, minwidth=100, stretch=True)

        for idx, row in enumerate(rows):
            values = [str(self._format_cell_value(col, row.get(col, ""))) for col in columns]
            source_row = source_rows[idx] if idx < len(source_rows) else {}
            item_id_raw = source_row.get("id")
            item_id = str(item_id_raw) if item_id_raw is not None else ""
            if item_id:
                widget.insert("", "end", iid=item_id, values=values)
            else:
                widget.insert("", "end", values=values)

    @staticmethod
    def _is_numeric_like(value: object) -> bool:
        if isinstance(value, bool):
            return False
        if isinstance(value, (int, float)):
            return True
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return False
            try:
                float(raw)
                return True
            except ValueError:
                return False
        return False

    def _format_cell_value(self, column: str, value: object) -> object:
        if column == "role":
            return self.USER_ROLE_RU.get(str(value), value)
        if column == "location":
            return self.TABLE_LOCATION_RU.get(str(value), value)
        if column == "status":
            text = str(value)
            if text in self.USER_STATUS_RU:
                return self.USER_STATUS_RU[text]
            if text in self.TABLE_STATUS_RU:
                return self.TABLE_STATUS_RU[text]
        if column == "has_window_view":
            return "Да" if bool(value) else "Нет"
        return value

    def _format_booking_row(self, row: dict[str, object]) -> dict[str, object]:
        formatted = dict(row)
        user_id_raw = formatted.get("user_id")
        table_id_raw = formatted.get("table_id")
        if user_id_raw is not None:
            try:
                user_id = int(user_id_raw)
                formatted["user_id"] = self.user_id_to_full_name.get(user_id, user_id_raw)
            except (TypeError, ValueError):
                pass
        if table_id_raw is not None:
            try:
                table_id = int(table_id_raw)
                formatted["table_id"] = self.table_id_to_number.get(table_id, table_id_raw)
            except (TypeError, ValueError):
                pass
        return formatted

    def _run_action(self, output_widget: ttk.Treeview, action) -> None:
        try:
            result = action()
            self._write_output(output_widget, result)
        except Exception as exc:
            messagebox.showerror("Ошибка", str(exc))

    @staticmethod
    def _get_selected_id(widget: ttk.Treeview) -> int:
        selected = widget.selection()
        if not selected:
            raise ValueError("Выберите запись в таблице.")
        return int(selected[0])

    def _on_close(self) -> None:
        try:
            self.data.close()
        finally:
            self.root.destroy()

    def _on_user_selected(self, _event: object) -> None:
        selected = self.users_output.selection()
        if not selected:
            return
        user = self.data.get_user(int(selected[0]))
        if not user:
            return
        self.user_first_name_var.set(str(user.get("first_name", "")))
        self.user_last_name_var.set(str(user.get("last_name", "")))
        self.user_phone_var.set(str(user.get("phone", "")))
        self.user_email_var.set(str(user.get("email", "")))
        self.user_password_var.set(str(user.get("password", "")))
        role_value = str(user.get("role", UserRole.GUEST.value))
        status_value = str(user.get("status", UserStatus.ACTIVE.value))
        self.user_role_var.set(self.USER_ROLE_RU.get(role_value, role_value))
        self.user_status_var.set(self.USER_STATUS_RU.get(status_value, status_value))

    def _on_table_selected(self, _event: object) -> None:
        selected = self.tables_output.selection()
        if not selected:
            return
        table = self.data.get_table(int(selected[0]))
        if not table:
            return
        self.table_number_var.set(str(table.get("table_number", "")))
        self.table_capacity_var.set(str(table.get("capacity", "")))
        location_value = str(table.get("location", TableLocation.MAIN_HALL.value))
        status_value = str(table.get("status", TableStatus.ACTIVE.value))
        self.table_location_var.set(self.TABLE_LOCATION_RU.get(location_value, location_value))
        self.table_status_var.set(self.TABLE_STATUS_RU.get(status_value, status_value))
        self.table_window_var.set(bool(table.get("has_window_view", False)))

    def _on_booking_selected(self, _event: object) -> None:
        selected = self.bookings_output.selection()
        if not selected:
            return
        booking = self.data.get_booking(int(selected[0]))
        if not booking:
            return
        user_id = int(booking.get("user_id", 0) or 0)
        table_id = int(booking.get("table_id", 0) or 0)
        self.booking_user_label_var.set(self.user_id_to_label.get(user_id, ""))
        self.booking_table_label_var.set(self.table_id_to_label.get(table_id, ""))
        self.booking_date_var.set(str(booking.get("booking_date", "")))
        self.booking_start_var.set(str(booking.get("start_time", ""))[:5])
        self.booking_end_var.set(str(booking.get("end_time", ""))[:5])
        self.booking_guest_count_var.set(str(booking.get("guest_count", "")))

    def _refresh_users(self) -> None:
        self._run_action(self.users_output, self.data.get_users)
        self._refresh_booking_lookup_values()

    def _refresh_tables(self) -> None:
        self._run_action(self.tables_output, self.data.get_tables)
        self._refresh_booking_lookup_values()

    def _refresh_bookings(self) -> None:
        self._run_action(self.bookings_output, self.data.get_bookings)

    def _refresh_all_tables(self) -> None:
        self._refresh_users()
        self._refresh_tables()
        self._refresh_bookings()

    def _on_tab_changed(self, _event: object) -> None:
        selected_tab = self.notebook.select()
        selected_text = self.notebook.tab(selected_tab, "text")
        if selected_text == "Пользователи":
            self._refresh_users()
        elif selected_text == "Столики":
            self._refresh_tables()
        elif selected_text == "Бронирования":
            self._refresh_bookings()

    def _refresh_booking_lookup_values(self) -> None:
        users = self.data.get_users()
        tables = self.data.get_tables()

        self.user_label_to_id = {}
        self.user_id_to_label = {}
        self.user_id_to_full_name = {}
        for user in users:
            user_id = int(user["id"])
            label = f'{user.get("first_name", "")} {user.get("last_name", "")}'.strip()
            if not label:
                label = f"Пользователь {user_id}"
            self.user_label_to_id[label] = user_id
            self.user_id_to_label[user_id] = label
            self.user_id_to_full_name[user_id] = label

        self.table_label_to_id = {}
        self.table_id_to_label = {}
        self.table_id_to_number = {}
        for table in tables:
            table_id = int(table["id"])
            location_value = str(table.get("location", ""))
            location_label = self.TABLE_LOCATION_RU.get(location_value, location_value)
            label = f'#{table.get("table_number", "")} ({location_label})'
            self.table_label_to_id[label] = table_id
            self.table_id_to_label[table_id] = label
            self.table_id_to_number[table_id] = str(table.get("table_number", ""))

        user_labels = list(self.user_label_to_id.keys())
        table_labels = list(self.table_label_to_id.keys())
        if not hasattr(self, "booking_user_box") or not hasattr(self, "booking_table_box"):
            return
        self.booking_user_box.configure(values=user_labels)
        self.booking_table_box.configure(values=table_labels)

        if user_labels and self.booking_user_label_var.get() not in self.user_label_to_id:
            self.booking_user_label_var.set(user_labels[0])
        if table_labels and self.booking_table_label_var.get() not in self.table_label_to_id:
            self.booking_table_label_var.set(table_labels[0])

    def _add_user(self) -> None:
        def action() -> int:
            user = User(
                id=0,
                first_name=self.user_first_name_var.get().strip(),
                last_name=self.user_last_name_var.get().strip(),
                phone=self.user_phone_var.get().strip(),
                email=self.user_email_var.get().strip(),
                password=self.user_password_var.get().strip(),
                role=UserRole(self.ROLE_RU_TO_EN[self.user_role_var.get().strip()]),
                status=UserStatus(self.USER_STATUS_RU_TO_EN[self.user_status_var.get().strip()]),
            )
            created_id = self.data.add_user(user)
            return created_id

        self._run_action(self.users_output, action)
        self._refresh_users()

    def _update_user(self) -> None:
        def action() -> int:
            user_id = self._get_selected_id(self.users_output)
            updates = {
                "first_name": self.user_first_name_var.get().strip(),
                "last_name": self.user_last_name_var.get().strip(),
                "phone": self.user_phone_var.get().strip(),
                "email": self.user_email_var.get().strip(),
                "password": self.user_password_var.get().strip(),
                "role": self.ROLE_RU_TO_EN.get(self.user_role_var.get().strip(), ""),
                "status": self.USER_STATUS_RU_TO_EN.get(self.user_status_var.get().strip(), ""),
            }
            updates = {k: v for k, v in updates.items() if v not in ("", None)}
            return self.data.update_user(user_id, updates)

        self._run_action(self.users_output, action)
        self._refresh_users()

    def _delete_user(self) -> None:
        self._run_action(
            self.users_output,
            lambda: self.data.delete_user(self._get_selected_id(self.users_output)),
        )
        self._refresh_users()

    def _add_table(self) -> None:
        def action() -> int:
            table = Table(
                id=0,
                table_number=int(self.table_number_var.get().strip()),
                location=TableLocation(self.TABLE_LOCATION_RU_TO_EN[self.table_location_var.get().strip()]),
                status=TableStatus(self.TABLE_STATUS_RU_TO_EN[self.table_status_var.get().strip()]),
                capacity=int(self.table_capacity_var.get().strip()),
                has_window_view=bool(self.table_window_var.get()),
            )
            created_id = self.data.add_table(table)
            return created_id

        self._run_action(self.tables_output, action)
        self._refresh_tables()

    def _update_table(self) -> None:
        def action() -> int:
            table_id = self._get_selected_id(self.tables_output)
            updates = {
                "table_number": self.table_number_var.get().strip(),
                "location": self.TABLE_LOCATION_RU_TO_EN.get(self.table_location_var.get().strip(), ""),
                "status": self.TABLE_STATUS_RU_TO_EN.get(self.table_status_var.get().strip(), ""),
                "capacity": self.table_capacity_var.get().strip(),
                "has_window_view": self.table_window_var.get(),
            }
            if updates["table_number"]:
                updates["table_number"] = int(updates["table_number"])
            if updates["capacity"]:
                updates["capacity"] = int(updates["capacity"])
            return self.data.update_table(table_id, updates)

        self._run_action(self.tables_output, action)
        self._refresh_tables()

    def _delete_table(self) -> None:
        self._run_action(
            self.tables_output,
            lambda: self.data.delete_table(self._get_selected_id(self.tables_output)),
        )
        self._refresh_tables()

    def _add_booking(self) -> None:
        def action() -> int:
            user_label = self.booking_user_label_var.get().strip()
            table_label = self.booking_table_label_var.get().strip()
            if user_label not in self.user_label_to_id:
                raise ValueError("Выберите пользователя из списка.")
            if table_label not in self.table_label_to_id:
                raise ValueError("Выберите стол из списка.")
            booking = Booking(
                id=0,
                user_id=self.user_label_to_id[user_label],
                table_id=self.table_label_to_id[table_label],
                booking_date=self._parse_date(self.booking_date_var.get()),
                start_time=self._parse_time(self.booking_start_var.get()),
                end_time=self._parse_time(self.booking_end_var.get()),
                guest_count=int(self.booking_guest_count_var.get().strip()),
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )
            created_id = self.data.add_booking(booking)
            return created_id

        self._run_action(self.bookings_output, action)
        self._refresh_bookings()

    def _update_booking(self) -> None:
        def action() -> int:
            booking_id = self._get_selected_id(self.bookings_output)
            updates: dict[str, object] = {}

            user_label = self.booking_user_label_var.get().strip()
            table_label = self.booking_table_label_var.get().strip()
            if user_label:
                if user_label not in self.user_label_to_id:
                    raise ValueError("Выберите пользователя из списка.")
                updates["user_id"] = self.user_label_to_id[user_label]
            if table_label:
                if table_label not in self.table_label_to_id:
                    raise ValueError("Выберите стол из списка.")
                updates["table_id"] = self.table_label_to_id[table_label]
            if self.booking_date_var.get().strip():
                updates["booking_date"] = self._parse_date(self.booking_date_var.get())
            if self.booking_start_var.get().strip():
                updates["start_time"] = self._parse_time(self.booking_start_var.get())
            if self.booking_end_var.get().strip():
                updates["end_time"] = self._parse_time(self.booking_end_var.get())
            if self.booking_guest_count_var.get().strip():
                updates["guest_count"] = int(self.booking_guest_count_var.get().strip())

            if {"table_id", "booking_date", "start_time", "end_time"} <= set(updates):
                is_free = self.data.check_table_availability(
                    table_id=updates["table_id"],
                    booking_date=updates["booking_date"],
                    start_time=updates["start_time"],
                    end_time=updates["end_time"],
                    exclude_booking_id=booking_id,
                )
                if not is_free:
                    raise ValueError("Стол забронирован или недоступен для бронирования")

            return self.data.update_booking(booking_id, updates)

        self._run_action(self.bookings_output, action)
        self._refresh_bookings()

    def _delete_booking(self) -> None:
        self._run_action(
            self.bookings_output,
            lambda: self.data.delete_booking(self._get_selected_id(self.bookings_output)),
        )
        self._refresh_bookings()

def run_app() -> None:
    """Запускает Tkinter GUI приложения бронирования."""
    root = tk.Tk()
    BookingApp(root)
    root.mainloop()
