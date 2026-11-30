from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import secrets
from abc import ABC, abstractmethod
from typing import Optional
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DATA_FILE = "data.json"

# ==============================================================================
# 1. CORE DOMAIN LOGIC: Maintenance, Tasks, Vehicles, User, Notifications
# ==============================================================================

def hash_password(raw_password: str) -> str:
    return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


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
    def __init__(self, user_id: int, username: str, passw_hash: str) -> None:
        self._id = user_id
        self._username = username
        self._passw = passw_hash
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
        return self._vehicles

    @property
    def passw(self) -> str:
        return self._passw

    def check_password(self, raw_passw: str) -> bool:
        return self._passw == hash_password(raw_passw)

    def add_vehicle(self, vehicle: Vehicle) -> None:
        self._vehicles.append(vehicle)

    def get_vehicles(self) -> list[Vehicle]:
        return list(self._vehicles)

    def remove_vehicle(self, vehicle_id: int) -> bool:
        initial_len = len(self._vehicles)
        self._vehicles = [v for v in self._vehicles if v.id != vehicle_id]
        return len(self._vehicles) < initial_len

# update user, pass and delete account added after AI code audit
    def update_username(self, username: str) -> None:
        self._username = username

    def update_password(self, raw_password: str) -> None:
        self._passw = hash_password(raw_password)

    def delete_account(self) -> None:
        self._vehicles.clear()


class NotificationService:
    def __init__(self) -> None:
        self._notif_id = 0
        self._notifications: list[dict] = []

    def check_due(self, user: User, today: dt.date) -> list[dict]:
        notifications = []
        for vehicle in user.get_vehicles():
            due_tasks = vehicle.get_due_tasks(today)
            for task in due_tasks:
                if task.reminders_on:
                    notifications.append(self.send_notification(user, vehicle, task))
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
# 2. JSON FILE PERSISTENCE (Saves & Loads Users + Vehicles Automatically)
# ==============================================================================

USERS: dict[str, User] = {}
SESSIONS: dict[str, str] = {}
notif_service = NotificationService()


def save_data() -> None:
    payload = {"users": []}
    for user in USERS.values():
        user_dict = {
            "id": user.id,
            "username": user.username,
            "passw_hash": user.passw,
            "vehicles": [],
        }
        for v in user.get_vehicles():
            user_dict["vehicles"].append({
                "id": v.id,
                "type": v.get_vehicle_type(),
                "model_name": v.model_name,
                "year": v.year,
                "odometer": v.odometer,
                "weekly_mileage": v.weekly_mileage,
                "category": v.category,
                "tasks": [
                    {
                        "name": t.name,
                        "interval_days": t.interval_days,
                        "last_done": str(t.last_done),
                        "reminders_on": t.reminders_on,
                    }
                    for t in v.schedule.tasks
                ],
            })
        payload["users"].append(user_dict)


# added after AI code audit, gives a readable message in case data cannot be saved
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
    except (OSError, TypeError) as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not save application data.",
        ) from exc
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def seed_default_data() -> None:
    demo_user = User(user_id=1, username="alex_driver", passw_hash=hash_password("telemetry2025"))
    v1 = Vehicle(
        vehicle_id=1,
        vehicle_type="ev",
        schedule=EVMaintenance(),
        model_name="Tesla Model 3 Long Range",
        year=2022,
        odometer=42850,
        weekly_mileage=280,
        category="Active Commuter",
    )
    v2 = Vehicle(
        vehicle_id=2,
        vehicle_type="hybrid",
        schedule=HybridMaintenance(),
        model_name="Toyota RAV4 Hybrid AWD",
        year=2020,
        odometer=68400,
        weekly_mileage=150,
        category="Active Commuter",
    )
    v2.schedule.tasks[0].mark_done(dt.date.today() - dt.timedelta(days=200))

    v3 = Vehicle(
        vehicle_id=3,
        vehicle_type="petrol",
        schedule=PetrolMaintenance(),
        model_name="Mazda MX-5 Miata Club",
        year=2018,
        odometer=31200,
        weekly_mileage=60,
        category="Seasonal / Weekend",
    )
    demo_user.add_vehicle(v1)
    demo_user.add_vehicle(v2)
    demo_user.add_vehicle(v3)
    USERS[demo_user.username.lower()] = demo_user
    save_data()


def load_data() -> None:
    if not os.path.exists(DATA_FILE):
        seed_default_data()
        return

## added after AI code audit, more error handling
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError("Could not load application data.") from exc
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        payload = json.load(f)

    for u_data in payload.get("users", []):
        user = User(
            user_id=u_data["id"],
            username=u_data["username"],
            passw_hash=u_data["passw_hash"],
        )
        for v_data in u_data.get("vehicles", []):
            schedule_cls = MAINTENANCE_BY_TYPE.get(v_data["type"], PetrolMaintenance)
            schedule = schedule_cls()
            saved_tasks = {t["name"]: t for t in v_data.get("tasks", [])}
            for task in schedule.tasks:
                if task.name in saved_tasks:
                    task.mark_done(dt.date.fromisoformat(saved_tasks[task.name]["last_done"]))
                    task.set_reminders(saved_tasks[task.name].get("reminders_on", True))

            vehicle = Vehicle(
                vehicle_id=v_data["id"],
                vehicle_type=v_data["type"],
                schedule=schedule,
                model_name=v_data["model_name"],
                year=v_data["year"],
                odometer=v_data["odometer"],
                weekly_mileage=v_data["weekly_mileage"],
                category=v_data.get("category", "Active Commuter"),
            )
            user.add_vehicle(vehicle)
        USERS[user.username.lower()] = user


load_data()


# ==============================================================================
# 3. FASTAPI APP & SESSION HELPERS
# ==============================================================================

app = FastAPI(title="Vehicle Telemetry & Maintenance API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_logged_in_user(request: Request) -> Optional[User]:
    token = request.cookies.get("session_token")
    if not token:
        return None
    username_key = SESSIONS.get(token)
    if not username_key:
        return None
    return USERS.get(username_key)


def require_user(request: Request) -> User:
    user = get_logged_in_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


# ==============================================================================
# 4. HTML PAGE ROUTES
# ==============================================================================

@app.get("/login")
def serve_login_page(request: Request):
    if get_logged_in_user(request):
        return RedirectResponse(url="/", status_code=302)
    return FileResponse("frontend/login.html")


@app.get("/register")
def serve_register_page(request: Request):
    if get_logged_in_user(request):
        return RedirectResponse(url="/", status_code=302)
    return FileResponse("frontend/registration.html")


@app.get("/")
def serve_vehicles_page(request: Request):
    if not get_logged_in_user(request):
        return RedirectResponse(url="/login", status_code=302)
    return FileResponse("frontend/vehiclemilmaint.html")


@app.get("/alerts")
def serve_alerts_page(request: Request):
    if not get_logged_in_user(request):
        return RedirectResponse(url="/login", status_code=302)
    return FileResponse("frontend/notifalertscenter.html")


@app.get("/calendar")
def serve_calendar_page(request: Request):
    if not get_logged_in_user(request):
        return RedirectResponse(url="/login", status_code=302)
    return FileResponse("frontend/notifcalendar.html")


# ==============================================================================
# 5. AUTHENTICATION & VEHICLE REST ENDPOINTS
# ==============================================================================

class AuthRequest(BaseModel):
    username: str
    password: str


class VehicleCreateRequest(BaseModel):
    model_name: str
    year: int
    powertrain: str
    odometer: int
    weekly_mileage: int
    category: Optional[str] = "Active Commuter"


class LogMileageRequest(BaseModel):
    miles_added: int


class TaskCompleteRequest(BaseModel):
    task_name: str
    completion_date: Optional[str] = None

# accountupdaterequest model added after AI code audit
class AccountUpdateRequest(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None

# registrationService class added after AI code audit
# requires username and password to have a certain amount of characters now
# returns 409 if username is taken
class RegistrationService:
    def register(
        self,
        username: str,
        password: str,
        response: Response,
    ) -> dict:
        clean_username = username.strip()
        if len(clean_username) < 3:
            raise HTTPException(status_code=400, detail="Username must be at least 3 characters.")
        if len(password) < 4:
            raise HTTPException(status_code=400, detail="Password must be at least 4 characters.")

        key = clean_username.lower()
        if key in USERS:
            raise HTTPException(status_code=409, detail="Username is already taken.")

        new_id = max([user.id for user in USERS.values()] or [0]) + 1
        new_user = User(
            user_id=new_id,
            username=clean_username,
            passw_hash=hash_password(password),
        )
        USERS[key] = new_user
        save_data()

        token = secrets.token_hex(24)
        SESSIONS[token] = key
        response.set_cookie(key="session_token", value=token, httponly=True, samesite="lax")
        return {"status": "success", "username": new_user.username}


registration_service = RegistrationService()

# changed after AI code audit, logic moved into RegistrationService; now just delegates
@app.post("/api/register")
def register_user(req: AuthRequest, response: Response):
    return registration_service.register(req.username, req.password, response)

@app.post("/api/register")
def register_user(req: AuthRequest, response: Response):
    clean_username = req.username.strip()
    if len(clean_username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters.")
    if len(req.password) < 4:
        raise HTTPException(status_code=400, detail="Password must be at least 4 characters.")

    key = clean_username.lower()
    if key in USERS:
        raise HTTPException(status_code=409, detail="Username is already taken.")

    new_id = max([u.id for u in USERS.values()] or [0]) + 1
    new_user = User(user_id=new_id, username=clean_username, passw_hash=hash_password(req.password))
    USERS[key] = new_user
    save_data()

    token = secrets.token_hex(24)
    SESSIONS[token] = key
    response.set_cookie(key="session_token", value=token, httponly=True, samesite="lax")
    return {"status": "success", "username": new_user.username}


@app.post("/api/login")
def login_user(req: AuthRequest, response: Response):
    key = req.username.strip().lower()
    user = USERS.get(key)
    if not user or not user.check_password(req.password):
        raise HTTPException(status_code=401, detail="Invalid username or password.")

    token = secrets.token_hex(24)
    SESSIONS[token] = key
    response.set_cookie(key="session_token", value=token, httponly=True, samesite="lax")
    return {"status": "success", "username": user.username}


@app.post("/api/logout")
def logout_user(request: Request, response: Response):
    token = request.cookies.get("session_token")
    if token and token in SESSIONS:
        del SESSIONS[token]
    response.delete_cookie(key="session_token")
    return {"status": "success"}


@app.get("/api/user")
def get_user_profile(request: Request):
    user = require_user(request)
    return {
        "id": user.id,
        "username": user.username,
        "vehicle_count": len(user.get_vehicles()),
    }

# added after AI code audit, lets a user change username, pass, or both
@app.patch("/api/user")
def update_user_account(req: AccountUpdateRequest, request: Request):
    user = require_user(request)
    old_key = user.username.lower()

    if req.username is not None:
        clean_username = req.username.strip()
        if len(clean_username) < 3:
            raise HTTPException(status_code=400, detail="Username must be at least 3 characters.")
        new_key = clean_username.lower()
        if new_key != old_key and new_key in USERS:
            raise HTTPException(status_code=409, detail="Username is already taken.")
        user.update_username(clean_username)
        if new_key != old_key:
            USERS.pop(old_key, None)
            USERS[new_key] = user
            for token, session_key in SESSIONS.items():
                if session_key == old_key:
                    SESSIONS[token] = new_key

    if req.password is not None:
        if len(req.password) < 4:
            raise HTTPException(status_code=400, detail="Password must be at least 4 characters.")
        user.update_password(req.password)

    save_data()
    return {"status": "success", "username": user.username}

# added after AI code audit, deletes user account
@app.delete("/api/user")
def delete_user_account(request: Request, response: Response):
    user = require_user(request)
    user.delete_account()
    USERS.pop(user.username.lower(), None)
    token = request.cookies.get("session_token")
    if token:
        SESSIONS.pop(token, None)
    response.delete_cookie(key="session_token")
    save_data()
    return {"status": "success", "message": "Account deleted"}


@app.get("/api/vehicles")
def list_vehicles(request: Request):
    user = require_user(request)
    today = dt.date.today()
    results = []
    total_fleet_miles = sum(v.odometer for v in user.get_vehicles())
    total_weekly_miles = sum(v.weekly_mileage for v in user.get_vehicles())

    for v in user.get_vehicles():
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
def add_vehicle(req: VehicleCreateRequest, request: Request):
    user = require_user(request)
    powertrain_key = req.powertrain.lower()
    schedule_cls = MAINTENANCE_BY_TYPE.get(powertrain_key)
    if not schedule_cls:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid powertrain '{req.powertrain}'. Must be one of: {list(MAINTENANCE_BY_TYPE.keys())}",
        )

    new_id = max([v.id for v in user.get_vehicles()] or [0]) + 1
    schedule = schedule_cls()

    if schedule.tasks:
        schedule.tasks[0].mark_done(dt.date.today() - dt.timedelta(days=schedule.tasks[0].interval_days))

    category = "Seasonal / Weekend" if req.weekly_mileage < 100 else (req.category or "Active Commuter")
    new_vehicle = Vehicle(
        vehicle_id=new_id,
        vehicle_type=powertrain_key,
        schedule=schedule,
        model_name=req.model_name.strip(),
        year=req.year,
        odometer=req.odometer,
        weekly_mileage=req.weekly_mileage,
        category=category,
    )
    user.add_vehicle(new_vehicle)
    save_data()
    return {"status": "success", "vehicle_id": new_id, "message": "Vehicle registered successfully"}


@app.delete("/api/vehicles/{vehicle_id}")
def delete_vehicle(vehicle_id: int, request: Request):
    user = require_user(request)
    success = user.remove_vehicle(vehicle_id)
    if not success:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    save_data()
    return {"status": "success", "message": f"Vehicle {vehicle_id} removed"}


@app.post("/api/vehicles/{vehicle_id}/log-miles")
def log_miles(vehicle_id: int, req: LogMileageRequest, request: Request):
    user = require_user(request)
    vehicle = next((v for v in user.get_vehicles() if v.id == vehicle_id), None)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    vehicle.odometer += req.miles_added
    save_data()
    return {"status": "success", "new_odometer": vehicle.odometer}


@app.post("/api/vehicles/{vehicle_id}/tasks/complete")
def complete_task(vehicle_id: int, req: TaskCompleteRequest, request: Request):
    user = require_user(request)
    vehicle = next((v for v in user.get_vehicles() if v.id == vehicle_id), None)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
# changed after AI code audit, date parsing moved inside try so a bad date returns 400, not 500
    try:
        done_date = (
            dt.date.fromisoformat(req.completion_date)
            if req.completion_date
            else dt.date.today()
        )

    done_date = dt.date.fromisoformat(req.completion_date) if req.completion_date else dt.date.today()
    try:
        vehicle.mark_done(req.task_name, done_date)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    save_data()
    return {"status": "success", "message": f"Task '{req.task_name}' marked complete"}


@app.get("/api/notifications")
def get_notifications(request: Request):
    user = require_user(request)
    today = dt.date.today()
    notifications = notif_service.check_due(user, today)
    return {
        "notifications": notifications,
        "count": len(notifications),
    }
    }
