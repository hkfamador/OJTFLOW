# OJTFlow REST & Async JSON API Specification

All mutating endpoints (`POST`, `DELETE`) require a valid `X-CSRFToken` HTTP header and an authenticated session cookie. Unauthorized roles receive `HTTP 403 Forbidden`.

| Method | Endpoint | Role | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/student/shift/toggle/` | `STUDENT` | Toggles active shift clock-in / clock-out timestamp. |
| `POST` | `/api/student/logs/` | `STUDENT` | Creates a new daily task log (`log_date`, `hours_rendered`, `task_summary`). |
| `DELETE` | `/api/student/logs/<id>/` | `STUDENT` | Deletes an unapproved (`PENDING` / `REJECTED`) daily log. |
| `POST` | `/api/student/reports/upload/` | `STUDENT` | Uploads a weekly PDF report (`<= 5 MB`, `application/pdf`, `%PDF-` signature). |
| `GET` | `/api/student/chart/` | `STUDENT` | Returns approved vs. pending daily hours series for Chart.js. |
| `GET` | `/api/faculty/students/` | `FACULTY` | Filters cohort trainees by `?risk=` and `?q=` and returns risk distribution counts. |
| `POST` | `/api/faculty/logs/<id>/review/` | `FACULTY` | Approves or rejects a student's daily log (`{"decision": "APPROVED"}`). |
| `POST` | `/api/faculty/milestones/` | `FACULTY` | Records a graded milestone evaluation (`0-100`). |
| `GET` | `/reports/export/<csv\|pdf>/` | Both | Honors Extra Credit: Generates downloadable CSV or ReportLab PDF DTR summary. |
