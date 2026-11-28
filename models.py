from __future__ import annotations

import datetime as dt
from abc import ABC, abstractmethod


class User:
    def __init__(self, user_id: int, username, passw) :
        self._id = user_id
        self.username = username
        self.passw = passw
        self._vehicles: list[Vehicle] = []

    @property
    def id(self) -> int:
        return self._id

    @property
    def username(self) -> str:
        return self._username

    @username.setter
    def username(self, username):
        self._username = username

    @passw.setter
    def passw(self, passw):
        self._passw = passw

    def check_password(self, passw: str) -> bool:
        return self._passw == passw
    
    def delete_account(self):
        self._username = ""
        self._passw = ""
        self._vehicles.clear()

    def add_vehicle(self, vehicle: Vehicle) -> None:
        self._vehicles.append(vehicle)

    def get_vehicles(self) -> list[Vehicle]:
        return list(self._vehicles)

    @property
    def vehicles(self) -> list[Vehicle]:
        return list(self._vehicles)

#-------NotificationService class----------------------

class NotificationService:
    def __init__(self) -> None:
        self._notif_id = 0
        self._notifications: list[dict] = []

    @property
    def notif_id(self) -> int:
        return self._notif_id

    @property
    def notifications(self) -> list[dict]:
        return list(self._notifications)

    def check_due(self, user: User, today: dt.date) -> list[dict]:
        notifications = []

        for vehicle in user.vehicles:
            due_tasks = vehicle.get_due_tasks(today)

            for task in due_tasks:
                if task.reminders_on:
                    notification = self.send_notification(user, task)
                    notifications.append(notification)

        return notifications

    def send_notification(
        self, user: User, task: MaintenanceTask
    ) -> dict:
        self._notif_id += 1

        message = (
            f"Hello {user.username}, your {task.name} maintenance is due."
        )

        notification = {
            "notif_id": self._notif_id,
            "message": message
        }

        self._notifications.append(notification)

        return notification

#-------Vehicle class----------------------

class Vehicle:
    def __init__(self, vehicle_id: int, vehicle_type: str, schedule: Maintenance) -> None:
        self._id = vehicle_id
        self._type = vehicle_type
        self._schedule = schedule

    @property
    def id(self) -> int:
        return self._id

    @property
    def schedule(self) -> Maintenance:
        return self._schedule

    def get_vehicle_type(self) -> str:
        return self._type

    def get_due_tasks(self, today: dt.date) -> list[MaintenanceTask]:
        return self._schedule.get_due_tasks(today)

    def mark_done(self, name: str, date: dt.date) -> None:
        self._schedule.mark_done(name, date)

#-------MaintenanceTask class----------------------

class MaintenanceTask:
    def __init__(
        self,
        name: str,
        interval_days: int,
        last_done: dt.date,
        reminders_on: bool = True,
    ) -> None:
        if interval_days <= 0:
            raise ValueError("interval_days must be a positive number of days")
        self._name = name
        self._interval_days = interval_days
        self._last_done = last_done
        self._reminders_on = reminders_on

    @property
    def name(self) -> str:
        return self._name

    @property
    def interval_days(self) -> int:
        return self._interval_days

    @property
    def last_done(self) -> dt.date:
        return self._last_done

    @property
    def reminders_on(self) -> bool:
        return self._reminders_on

    def next_due(self) -> dt.date:
        return self._last_done + dt.timedelta(days=self._interval_days)

    def is_due(self, today: dt.date) -> bool:
        return self.next_due() <= today

    def mark_done(self, d: dt.date) -> None:
        self._last_done = d

    def set_reminders(self, on: bool) -> None:
        self._reminders_on = on

#-------Maintenance class----------------------

class Maintenance(ABC):
    def __init__(self) -> None:
        self._tasks: list[MaintenanceTask] = []
        self.build_tasks()

    @property
    def tasks(self) -> list[MaintenanceTask]:
        return list(self._tasks)

    @abstractmethod
    def build_tasks(self) -> None:
        ...

    def get_due_tasks(self, today: dt.date) -> list[MaintenanceTask]:
        return [task for task in self._tasks if task.is_due(today)]

    def mark_done(self, name: str, date: dt.date) -> None:
        for task in self._tasks:
            if task.name == name:
                task.mark_done(date)
                return
        raise ValueError(f"No maintenance task named {name!r}")

#-------PetrolMaintenance class----------------------

class PetrolMaintenance(Maintenance):
    def __init__(self, oil_days: int = 180, plug_days: int = 730) -> None:
        self._oil_days = oil_days
        self._plug_days = plug_days
        super().__init__()

    def build_tasks(self) -> None:
        today = dt.date.today()
        self._tasks.append(MaintenanceTask("oil_change", self._oil_days, today))
        self._tasks.append(MaintenanceTask("spark_plugs", self._plug_days, today))

#-------DieselMaintenance class----------------------

class DieselMaintenance(Maintenance):
    def __init__(self, oil_days: int = 180, filter_days: int = 365) -> None:
        self._oil_days = oil_days
        self._filter_days = filter_days
        super().__init__()

    def build_tasks(self) -> None:
        today = dt.date.today()
        self._tasks.append(MaintenanceTask("oil_change", self._oil_days, today))
        self._tasks.append(MaintenanceTask("fuel_filter", self._filter_days, today))

#-------HybridMaintenance class----------------------

class HybridMaintenance(Maintenance):
    def __init__(self, oil_days: int = 180, battery_days: int = 365) -> None:
        self._oil_days = oil_days
        self._battery_days = battery_days
        super().__init__()

    def build_tasks(self) -> None:
        today = dt.date.today()
        self._tasks.append(MaintenanceTask("oil_change", self._oil_days, today))
        self._tasks.append(MaintenanceTask("battery_check", self._battery_days, today))

#-------EVMaintenance class----------------------

class EVMaintenance(Maintenance):
    def __init__(self, battery_days: int = 365) -> None:
        self._battery_days = battery_days
        super().__init__()

    def build_tasks(self) -> None:
        today = dt.date.today()
        self._tasks.append(MaintenanceTask("battery_check", self._battery_days, today))


MAINTENANCE_BY_TYPE: dict[str, type[Maintenance]] = {
    "petrol": PetrolMaintenance,
    "diesel": DieselMaintenance,
    "hybrid": HybridMaintenance,
    "ev": EVMaintenance,
}
