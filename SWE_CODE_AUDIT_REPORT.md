# SWE Code Audit Report

> This report is based on a static review of the project files available at the time of the audit. The application was not run as part of this review. The report is intended to help identify areas for further review; it is not a course grade or a guarantee of runtime correctness.

## 1. Audit information

| Field | Value |
| --- | --- |
| Auditor | SWE Code Auditor |
| Version | 1.0.2 |
| Project | 2026Fall-CarMaintenanceApplication |
| Audit date | 2026-11-30 |
| Scope | Full project |
| Main language(s) | Python, HTML, JavaScript |

## 2. Summary

The project contains a FastAPI/Python backend, JSON persistence, and several HTML/JavaScript pages for login, registration, fleet management, notifications, and a maintenance calendar. The available class diagram and the vehicle-addition sequence diagram could be inspected, and the implementation matches most of the central domain model and the sequence for adding a vehicle.

The most important coding concern is error handling around maintenance completion and JSON persistence: an invalid optional completion date can bypass the endpoint's `ValueError` handler, and startup/file operations do not handle malformed or inaccessible data. The class diagram is also only partly complete for `User`: vehicle operations are represented, but account update and deletion operations shown in the diagram do not have clear implementations. Naming and responsibility organization are generally understandable, with one concentrated class/module being large enough to merit future separation.

## 3. Audit status

| Area | Status | Summary |
| --- | --- | --- |
| Class diagram and implementation | Needs improvement | The central domain classes, maintenance subclasses, attributes, and associations are largely reflected in code. Several `User` operations shown in the diagram have no clear implementation. |
| Sequence diagram(s) and feature implementation | Compliant | The inspected vehicle-registration sequence matches the source-level flow from the browser form through `POST /api/vehicles`, maintenance schedule creation, `Vehicle` creation, and adding the vehicle to `User`. |
| Naming conventions | Needs improvement | Python methods and variables generally use `snake_case` and classes use `CapWords`; repeated password abbreviations and vague short parameters reduce clarity. |
| Exception and error handling | Issue identified | Invalid completion dates and JSON/file I/O failures are not handled at appropriate application boundaries. |
| Code organization | Needs improvement | Responsibilities are separated with section comments and page-specific front-end scripts, but `main.py` combines domain, persistence, authentication, routing, and API behavior in one 662-line module. |

## 4. Project files reviewed

### Source files

- [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py) - Python domain model, persistence, session handling, FastAPI routes, and API endpoints.
- [frontend/login.html](/C:/Users/molly/2026Fall-CarMaintenanceApplication/frontend/login.html) - login page and `/api/login` browser interaction.
- [frontend/registration.html](/C:/Users/molly/2026Fall-CarMaintenanceApplication/frontend/registration.html) - registration page and `/api/register` browser interaction.
- [frontend/vehiclemilmaint.html](/C:/Users/molly/2026Fall-CarMaintenanceApplication/frontend/vehiclemilmaint.html) - fleet UI and vehicle add/delete/mileage interactions.
- [frontend/notifalertscenter.html](/C:/Users/molly/2026Fall-CarMaintenanceApplication/frontend/notifalertscenter.html) - notification center and task completion interactions.
- [frontend/notifcalendar.html](/C:/Users/molly/2026Fall-CarMaintenanceApplication/frontend/notifcalendar.html) - maintenance calendar and task completion interactions.
- [data.json](/C:/Users/molly/2026Fall-CarMaintenanceApplication/data.json) - persisted user, vehicle, and maintenance task data.
- [README.md](/C:/Users/molly/2026Fall-CarMaintenanceApplication/README.md) - project description and team information.

### Design diagrams

| File | Type or feature | Review status | Notes |
| --- | --- | --- | --- |
| [Intro to Software Engineering Project UML.drawio(1).png](/C:/Users/molly/2026Fall-CarMaintenanceApplication/Intro%20to%20Software%20Engineering%20Project%20UML.drawio(1).png) | Class diagram | Inspected | The image was readable and shows `RegistrationService`, `User`, `Vehicle`, `Maintenance`, `MaintenanceTask`, concrete maintenance classes, and `NotificationService`. |
| [Car App Sequence Diagram.drawio.png](/C:/Users/molly/2026Fall-CarMaintenanceApplication/Car%20App%20Sequence%20Diagram.drawio.png) | Sequence diagram for adding a vehicle | Inspected | The image was readable and shows the user/UI, FastAPI backend, `User`, `Vehicle`, `Maintenance`, and `MaintenanceTask` interactions. |

## 5. Findings

### F-01: Diagrammed account operations are absent or unclear

- **Area:** Class diagram
- **Status:** Needs improvement
- **Severity:** Medium
- **Evidence:** [Intro to Software Engineering Project UML.drawio(1).png](/C:/Users/molly/2026Fall-CarMaintenanceApplication/Intro%20to%20Software%20Engineering%20Project%20UML.drawio(1).png) class diagram `User` box; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:186-225) `User` implementation.
- **Observation:** The class diagram shows `User` account operations such as account deletion and name/password updates. The implementation provides `username` and `passw` properties plus `check_password`, `add_vehicle`, `get_vehicles`, and `remove_vehicle`, but no clear `delete_account` or password-update method and no corresponding API routes.
- **Why it matters:** Account management behavior represented in the design is not visibly available in the implementation, so maintainers cannot trace that portion of the model to executable code.
- **Recommendation:** If account deletion and name/password updates are required features, add matching methods/routes. If those features were intentionally omitted, remove or clearly mark them in a future diagram revision.

### F-02: Invalid task completion dates can bypass the endpoint's error handler

- **Area:** Exception and error handling
- **Status:** Issue identified
- **Severity:** Medium
- **Evidence:** [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:637-651).
- **Observation:** `complete_task` calls `dt.date.fromisoformat(req.completion_date)` before entering the local `try/except`. That conversion raises `ValueError` for an invalid date, but the `try/except` begins only after conversion and handles only `vehicle.mark_done`.
- **Why it matters:** A caller that supplies an invalid date could receive an unstructured server error instead of the endpoint's intended HTTP 400 response.
- **Recommendation:** Validate and convert `completion_date` within the endpoint's handled path, then raise `HTTPException(status_code=400, ...)` with a clear message for invalid ISO dates.

### F-03: Persistence loading and saving do not have application-level error handling

- **Area:** Exception and error handling
- **Status:** Issue identified
- **Severity:** Medium
- **Evidence:** [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:270-301) `save_data`; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:345-379) `load_data`; [data.json](/C:/Users/molly/2026Fall-CarMaintenanceApplication/data.json:1-95).
- **Observation:** `save_data` directly opens and writes `data.json`, while `load_data` directly opens and calls `json.load`. There are no specific handlers for file access errors or malformed JSON. This occurs during module startup and after registration/vehicle mutations.
- **Why it matters:** An inaccessible or malformed persistence file can prevent startup or interrupt data-changing API operations without a clear application response.
- **Recommendation:** Handle expected persistence failures at startup and mutation boundaries, return useful API errors where applicable, and avoid silently continuing after a failed write.

### F-04: Password and short parameter names are less clear and consistent

- **Area:** Naming conventions
- **Status:** Needs improvement
- **Severity:** Low
- **Evidence:** [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:21-23) `hash_password`; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:62-66) `d` and `on`; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:186-214) `passw`, `passw_hash`, and `raw_passw`.
- **Observation:** Public Python behavior follows `snake_case`, `CapWords`, and established property patterns. However, `passw` and `passw_hash` are abbreviated variants of “password,” and `d`/`on` are short enough to require context.
- **Why it matters:** The shorter names make it easier to confuse fields with one another and are less descriptive than the rest of the model.
- **Recommendation:** If account terminology is retained, prefer `password_hash` and `raw_password` consistently and use descriptive parameter names such as `completed_date` and `reminders_enabled`.

### F-05: `main.py` combines several application responsibilities

- **Area:** Code organization
- **Status:** Needs improvement
- **Severity:** Low
- **Evidence:** [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:1-18) imports and configuration; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:25-258) domain classes; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:265-379) persistence; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:400-662) sessions and HTTP routes.
- **Observation:** The file is divided by clear section comments, and the project is small, so the layout remains understandable. It nevertheless combines domain objects, JSON storage, authentication state, page routing, request models, and API endpoints in a single module.
- **Why it matters:** Changes to persistence or authentication can require editing the same file as unrelated domain/API behavior, making maintenance more error-prone as features grow.
- **Recommendation:** If the project expands, separate domain models, persistence, authentication, and route modules while preserving the existing public behavior.

## 6. UML comparison

### 6.1 Class diagram

| Diagram element | Expected design | Implementation evidence | Assessment |
| --- | --- | --- | --- |
| `RegistrationService` | Registration service is diagrammed and owns/uses the `User` list for registration. | Registration behavior is implemented directly in `register_user` and global `USERS`; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:265-267), [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:483-504). | Renamed/combined responsibility: no separate `RegistrationService` class, but the route performs the stated registration responsibility. |
| `User` | Stores id, username, password, and owned vehicles; supports account and vehicle operations. | [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:186-225) implements id, username, password hash, vehicle list, password check, add/get/remove vehicle. | Partially compliant; account update/delete operations shown in the diagram lack clear implementation. |
| `Vehicle` | Stores id, type, schedule and supports type/due/complete operations. | [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:147-184) implements these responsibilities and a schedule reference. | Compliant. |
| `Maintenance` | Abstract maintenance schedule containing tasks and due/build/complete behavior. | [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:69-91) defines the abstract base; subclasses at [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:93-136). | Compliant. |
| `MaintenanceTask` | Stores name, interval, last-done date, and reminder state; calculates due date and supports completion/reminders. | [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:25-66) implements these fields and operations. | Compliant. |
| `PetrolMaintenance`, `DieselMaintenance`, `HybridMaintenance`, `EVMaintenance` | Concrete maintenance schedules specialize task construction. | [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:93-136) defines all four subclasses and `build_tasks` implementations. | Compliant. |
| `Maintenance` to `MaintenanceTask` composition/aggregation | The design shows a schedule owning or referencing a collection of tasks. | `Maintenance` stores `_tasks: list[MaintenanceTask]` and creates tasks in subclass `build_tasks`; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:69-82), [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:99-135). | Compliant at the object-lifecycle/collection level; exact UML ownership semantics are not established by the diagram alone. |
| `User` to `Vehicle` association | The diagram shows an ownership association between users and vehicles. | `User` stores `_vehicles: list[Vehicle]` and exposes add/get/remove operations; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:186-225). | Compliant. |
| `Vehicle` to `Maintenance` association | The diagram shows a vehicle referencing a maintenance schedule. | `Vehicle` stores `_schedule: Maintenance` and delegates due/completion operations; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:147-184). | Compliant. |
| `NotificationService` | Checks due tasks and sends notifications. | [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:228-260) implements `check_due` and `send_notification`. | Compliant. |

### 6.2 Sequence diagram

#### `Car App Sequence Diagram.drawio.png` - Add vehicle

| Participant or message | Expected interaction | Implementation evidence | Assessment |
| --- | --- | --- | --- |
| Browser/User submits vehicle registration | The page sends vehicle data and then shows success or status. | The vehicle form validates basic values and POSTs to `/api/vehicles`; [frontend/vehiclemilmaint.html](/C:/Users/molly/2026Fall-CarMaintenanceApplication/frontend/vehiclemilmaint.html:725-755). | Compliant. |
| FastAPI backend receives vehicle data | The backend receives powertrain, model, year, odometer, and mileage and validates powertrain. | `VehicleCreateRequest` declares these fields and `add_vehicle` validates `powertrain`; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:465-472), [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:583-614). | Compliant. |
| Create maintenance schedule | The backend creates the schedule corresponding to the selected vehicle type. | `add_vehicle` looks up `MAINTENANCE_BY_TYPE` and constructs the selected schedule class; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:139-145), [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:585-599). | Compliant. |
| Create `MaintenanceTask` objects | Schedule construction creates task objects for that powertrain. | Concrete `build_tasks` methods append `MaintenanceTask` instances; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:99-136). | Compliant. |
| Create `Vehicle` and add it to `User` | The backend creates a vehicle and associates it with the logged-in user. | `add_vehicle` creates `Vehicle` and calls `user.add_vehicle`; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:600-614), [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:216-217). | Compliant. |
| Return success and render status | The sequence shows vehicle-added confirmation returned to the page. | The endpoint returns success fields and the browser reloads fleet data after a successful POST; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:613-614), [frontend/vehiclemilmaint.html](/C:/Users/molly/2026Fall-CarMaintenanceApplication/frontend/vehiclemilmaint.html:748-755). | Compliant. |
| Invalid powertrain / error response | The sequence's visible branches must match the implementation if applicable. | The implementation explicitly returns HTTP 400 for an unknown powertrain; [main.py](/C:/Users/molly/2026Fall-CarMaintenanceApplication/main.py:587-594). | The diagram did not clearly identify this branch, so no mismatch is claimed; the implementation has an additional clear validation branch. |

## 7. Items unable to verify

- The class diagram image is readable, but exact association multiplicities and method signatures for every diagram element could not be interpreted as text. The source evidence was compared for the clearly readable classes and relationships.
- The sequence diagram image is readable for the vehicle-addition flow, but no separate sequence diagram file or a machine-readable form was available for additional named features.
- Static inspection cannot establish whether FastAPI, browser JavaScript, JSON writes, session cookies, or external CDN assets behave successfully at runtime.
- Registration, login, completion, mileage, notification, and persistence behavior are traced through source but were not run as part of this audit.

## 8. Practical next steps

1. Fix validation of `completion_date` in `complete_task` so invalid values produce HTTP 400.
2. Add explicit handling for JSON read/write failures and malformed data.
3. Decide whether diagrammed account update/deletion operations are required; implement or remove them consistently.
4. Rename password-related fields and short parameters for clearer code.
5. Consider separating `main.py` into domain, persistence, authentication, and route modules if the application continues to grow.

The audit was based on static inspection and does not establish runtime correctness.
