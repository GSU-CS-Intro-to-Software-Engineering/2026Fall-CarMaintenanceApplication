from __future__ import annotations

import datetime as dt
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ==============================================================================
# 1. CORE DOMAIN LOGIC: Maintenance, Tasks, Vehicles, User, Notifications
# ==============================================================================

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


class Maintenance(ABC):
    def __init__(self) -> None:
        self._tasks: list[MaintenanceTask] = []
        self.build_tasks()

    @property
    def tasks(self) -> list[MaintenanceTask]:
        return list(self._tasks)

    @abstractmethod
    def build_tasks(self) -> None:
        pass

    def get_due_tasks(self, today: dt.date) -> list[MaintenanceTask]:
        return [task for task in self._tasks if task.is_due(today)]

    def mark_done(self, name: str, date: dt.date) -> None:
        for task in self._tasks:
            if task.name == name:
                task.mark_done(date)
                return
        raise ValueError(f"No maintenance task named {name!r}")


class PetrolMaintenance(Maintenance):
    def __init__(self, oil_days: int = 180, plug_days: int = 730) -> None:
        self._oil_days = oil_days
        self._plug_days = plug_days
        super().__init__()

    def build_tasks(self) -> None:
        today = dt.date.today()
        self._tasks.append(MaintenanceTask("oil_change", self._oil_days, today))
        self._tasks.append(MaintenanceTask("spark_plugs", self._plug_days, today))


class DieselMaintenance(Maintenance):
    def __init__(self, oil_days: int = 180, filter_days: int = 365) -> None:
        self._oil_days = oil_days
        self._filter_days = filter_days
        super().__init__()

    def build_tasks(self) -> None:
        today = dt.date.today()
        self._tasks.append(MaintenanceTask("oil_change", self._oil_days, today))
        self._tasks.append(MaintenanceTask("fuel_filter", self._filter_days, today))


class HybridMaintenance(Maintenance):
    def __init__(self, oil_days: int = 180, battery_days: int = 365) -> None:
        self._oil_days = oil_days
        self._battery_days = battery_days
        super().__init__()

    def build_tasks(self) -> None:
        today = dt.date.today()
        self._tasks.append(MaintenanceTask("oil_change", self._oil_days, today))
        self._tasks.append(MaintenanceTask("battery_check", self._battery_days, today))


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


class Vehicle:
    def __init__(
        self,
        vehicle_id: int,
        vehicle_type: str,
        schedule: Maintenance,
        model_name: str = "Vehicle",
        year: int = 2024,
        odometer: int = 0,
        weekly_mileage: int = 0,
        category: str = "Active Commuter",
    ) -> None:
        self._id = vehicle_id
        self._type = vehicle_type.lower()
        self._schedule = schedule
        self.model_name = model_name
        self.year = year
        self.odometer = odometer
        self.weekly_mileage = weekly_mileage
        self.category = category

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


class User:
    def __init__(self, user_id: int, username: str, passw: str) -> None:
        self._id = user_id
        self._username = username
        self._passw = passw
        self._vehicles: list[Vehicle] = []

    @property
    def id(self) -> int:
        return self._id

    @property
    def username(self) -> str:
        return self._username

    @username.setter
    def username(self, username: str) -> None:
        self._username = username

    @property
    def vehicles(self) -> list[Vehicle]:
        """Property alias so user.vehicles works seamlessly."""
        return self._vehicles

    @property
    def passw(self) -> str:
        return self._passw

    @passw.setter
    def passw(self, passw: str) -> None:
        self._passw = passw

    def check_password(self, passw: str) -> bool:
        return self._passw == passw

    def delete_account(self) -> None:
        self._username = ""
        self._passw = ""
        self._vehicles.clear()

    def add_vehicle(self, vehicle: Vehicle) -> None:
        self._vehicles.append(vehicle)

    def get_vehicles(self) -> list[Vehicle]:
        return list(self._vehicles)

    def remove_vehicle(self, vehicle_id: int) -> bool:
        initial_len = len(self._vehicles)
        self._vehicles = [v for v in self._vehicles if v.id != vehicle_id]
        return len(self._vehicles) < initial_len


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
        for vehicle in user.get_vehicles():
            due_tasks = vehicle.get_due_tasks(today)
            for task in due_tasks:
                if task.reminders_on:
                    notification = self.send_notification(user, vehicle, task)
                    notifications.append(notification)
        return notifications

    def send_notification(
        self, user: User, vehicle: Vehicle, task: MaintenanceTask
    ) -> dict:
        self._notif_id += 1
        readable_task = task.name.replace("_", " ").title()
        message = f"Hello {user.username}, your {readable_task} maintenance is due for {vehicle.model_name}."
        notification = {
            "notif_id": self._notif_id,
            "vehicle_id": vehicle.id,
            "vehicle_name": vehicle.model_name,
            "task_name": task.name,
            "message": message,
            "due_date": str(task.next_due()),
            "status": "due_now",
        }
        self._notifications.append(notification)
        return notification


# ==============================================================================
# 2. FASTAPI APP & REST ENDPOINTS
# ==============================================================================

app = FastAPI(title="Vehicle Telemetry & Maintenance API")

@app.get("/")
def serve_vehicles_page():
    return FileResponse("frontend/vehiclemilmaint.html")

@app.get("/alerts")
def serve_alerts_page():
    return FileResponse("frontend/notifalertscenter.html")

@app.get("/calendar")
def serve_calendar_page():
    return FileResponse("frontend/notifcalendar.html")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory database initialization matching your UI default state
current_user = User(user_id=1, username="alex_driver", passw="telemetry2025")
notif_service = NotificationService()

# Seed default fleet
v1 = Vehicle(
    vehicle_id=1,
    vehicle_type="ev",
    schedule=EVMaintenance(),
    model_name="2022 Tesla Model 3 Long Range",
    year=2022,
    odometer=42850,
    weekly_mileage=280,
    category="Active Commuter",
)
v2 = Vehicle(
    vehicle_id=2,
    vehicle_type="hybrid",
    schedule=HybridMaintenance(),
    model_name="2020 Toyota RAV4 Hybrid AWD",
    year=2020,
    odometer=68400,
    weekly_mileage=150,
    category="Active Commuter",
)
# Simulate overdue oil change on RAV4 for notification demonstration
v2.schedule.tasks[0].mark_done(dt.date.today() - dt.timedelta(days=200))

v3 = Vehicle(
    vehicle_id=3,
    vehicle_type="petrol",
    schedule=PetrolMaintenance(),
    model_name="2018 Mazda MX-5 Miata Club",
    year=2018,
    odometer=31200,
    weekly_mileage=60,
    category="Seasonal / Weekend",
)

current_user.add_vehicle(v1)
current_user.add_vehicle(v2)
current_user.add_vehicle(v3)


# --- Request Models ---
class VehicleCreateRequest(BaseModel):
    model_name: str
    year: int
    powertrain: str  # 'ev', 'hybrid', 'petrol', 'diesel'
    odometer: int
    weekly_mileage: int
    category: Optional[str] = "Active Commuter"


class LogMileageRequest(BaseModel):
    miles_added: int


class TaskCompleteRequest(BaseModel):
    task_name: str
    completion_date: Optional[str] = None  # Format 'YYYY-MM-DD'

# --- API Routes ---
@app.get("/api/user")
def get_user_profile():
    return {
        "id": current_user.id,
        "username": current_user.username,
        "vehicle_count": len(current_user.get_vehicles()),
    }


@app.get("/api/vehicles")
def list_vehicles():
    today = dt.date.today()
    results = []
    total_fleet_miles = sum(v.odometer for v in current_user.get_vehicles())
    total_weekly_miles = sum(v.weekly_mileage for v in current_user.get_vehicles())

    for v in current_user.get_vehicles():
        due_tasks = v.get_due_tasks(today)
        results.append({
            "id": v.id,
            "model_name": v.model_name,
            "year": v.year,
            "type": v.get_vehicle_type(),
            "category": v.category,
            "odometer": v.odometer,
            "weekly_mileage": v.weekly_mileage,
            "tasks": [
                {
                    "name": t.name,
                    "title": t.name.replace("_", " ").title(),
                    "interval_days": t.interval_days,
                    "last_done": str(t.last_done),
                    "next_due": str(t.next_due()),
                    "is_due": t.is_due(today),
                    "reminders_on": t.reminders_on,
                }
                for t in v.schedule.tasks
            ],
            "due_tasks": [t.name for t in due_tasks if t.reminders_on],
            "has_alert": any(t.reminders_on for t in due_tasks),
        })

    return {
        "vehicles": results,
        "summary": {
            "total_vehicles": len(results),
            "total_fleet_mileage": total_fleet_miles,
            "total_weekly_mileage": total_weekly_miles,
            "pending_tasks": sum(len(v["due_tasks"]) for v in results),
        },
    }


@app.post("/api/vehicles")
def add_vehicle(req: VehicleCreateRequest):
    powertrain_key = req.powertrain.lower()
    schedule_cls = MAINTENANCE_BY_TYPE.get(powertrain_key)
    if not schedule_cls:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid powertrain '{req.powertrain}'. Must be one of: {list(MAINTENANCE_BY_TYPE.keys())}",
        )

    new_id = max([v.id for v in current_user.get_vehicles()] or [0]) + 1
    schedule = schedule_cls()

    # Make the first task due immediately so a notification appears right away
    if schedule.tasks:
        schedule.tasks[0].mark_done(dt.date.today() - dt.timedelta(days=schedule.tasks[0].interval_days))

    new_vehicle = Vehicle(
        vehicle_id=new_id,
        vehicle_type=powertrain_key,
        schedule=schedule,
        model_name=f"{req.year} {req.model_name}",
        year=req.year,
        odometer=req.odometer,
        weekly_mileage=req.weekly_mileage,
        category=req.category or "Active Commuter",
    )
    current_user.add_vehicle(new_vehicle)
    return {"status": "success", "vehicle_id": new_id, "message": "Vehicle registered successfully"}


@app.delete("/api/vehicles/{vehicle_id}")
def delete_vehicle(vehicle_id: int):
    success = current_user.remove_vehicle(vehicle_id)
    if not success:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return {"status": "success", "message": f"Vehicle {vehicle_id} removed"}


@app.post("/api/vehicles/{vehicle_id}/log-miles")
def log_miles(vehicle_id: int, req: LogMileageRequest):
    vehicle = next((v for v in current_user.get_vehicles() if v.id == vehicle_id), None)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    vehicle.odometer += req.miles_added
    return {"status": "success", "new_odometer": vehicle.odometer}


@app.post("/api/vehicles/{vehicle_id}/tasks/complete")
def complete_task(vehicle_id: int, req: TaskCompleteRequest):
    vehicle = next((v for v in current_user.get_vehicles() if v.id == vehicle_id), None)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    done_date = dt.date.fromisoformat(req.completion_date) if req.completion_date else dt.date.today()
    try:
        vehicle.mark_done(req.task_name, done_date)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {"status": "success", "message": f"Task '{req.task_name}' marked complete"}


@app.get("/api/notifications")
def get_notifications():
    today = dt.date.today()
    notifications = notif_service.check_due(current_user, today)
    return {
        "notifications": notifications,
        "count": len(notifications),
    }


# ==============================================================================
# 3. UNIT TESTS (Runs if script executed directly via `python main.py`)
# ==============================================================================

if __name__ == "__main__":
    import unittest

    class BackendTests(unittest.TestCase):
        def test_petrol_maintenance(self):
            petrol = PetrolMaintenance(oil_days=180, plug_days=730)
            self.assertEqual([t.name for t in petrol.tasks], ["oil_change", "spark_plugs"])

        def test_user_add_and_remove(self):
            user = User(10, "test_user", "pass")
            v = Vehicle(1, "ev", EVMaintenance(), model_name="Test EV")
            user.add_vehicle(v)
            self.assertEqual(len(user.vehicles), 1)
            self.assertEqual(user.vehicles[0].model_name, "Test EV")
            user.remove_vehicle(1)
            self.assertEqual(len(user.vehicles), 0)

        def test_check_password(self):
            user = User(10, "test_user", "mypassword")
            self.assertTrue(user.check_password("mypassword"))
            self.assertFalse(user.check_password("wrong"))

    unittest.main()