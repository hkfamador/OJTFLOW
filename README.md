# Automated Internship & Capstone Tracking System (OJT Manager)

| | |
| :--- | :--- |
| **Course** | **ICT 07: Web Design and Development** *(Final Project — Option C)* |
| **Submitted by** | **Famador, Hannah Kaye S.** & **Juromay, Lyca B.** |
| **Live Demo** | **[https://ojtflow.onrender.com](https://ojtflow.onrender.com)** |

> **Note:** Hosted on Render's free tier — the initial load may take 30–50 seconds while the server wakes up.

A centralized full-stack web portal for tracking student OJT hours, daily task logs, weekly PDF accomplishment reports, and faculty advisor evaluations.

---
## Project Specifications & Rubric Alignment

| Requirement Area | Implementation in OJTFlow |
| :--- | :--- |
| **Tech Stack** | **Backend:** Python (Django), MySQL (TiDB Cloud) in 3NF with foreign keys & ORM aggregations<br>**Frontend:** HTML5, CSS3, Bootstrap 5, Vanilla ES6+ (`fetch()` API), and Chart.js<br>**Hosting:** Gunicorn, WhiteNoise, and `.env` isolation on Render |
| **Student Trainee** | Live clock-in/clock-out shift timer, daily task logs, 486-hour progress bar, and weekly PDF report uploads |
| **Faculty Advisor** | Daily log approvals, milestone grading, Chart.js cohort analytics, and live AJAX risk-status filtering (`On Track`, `Needs Attention`, `At Risk`) |
| **Security & Integrity** | PBKDF2 password hashing, custom RBAC middleware (`HTTP 403`), CSRF tokens on `fetch()` calls, XSS escaping, and strict PDF MIME/size validation |
| **Honors / Extra Credit** | **1. ReportLab PDF Engine:** Automated downloadable Daily Time Record (DTR) PDF summaries<br>**2. Security Middleware:** Custom API rate limiting and administrative audit logging[cite: 3, 4, 5, 6, 7] |
---

## Demo Accounts

All seeded accounts use the password **`Password123!`**:

| Role | Username | Password |
| :--- | :--- | :--- |
| **Faculty Advisor** | `lyca.juromay` | `Password123!` |
| **Student Trainee** | `hannah.famador` *(or any seeded `firstname.lastname`)* | `Password123!` |

---

## Repository Structure

```text
project-root/
├── backend/
│   ├── app/             # Models (3NF), Views, Custom RBAC & Audit Middleware
│   ├── config/          # Django Settings, DB Config, URL Routing
│   └── manage.py
├── static/
│   ├── css/             # Custom Styling & Dark/Light Theme Variables
│   └── js/              # ES6+ Fetch Controllers, Chart.js & Theme Toggle
├── templates/           # Responsive HTML5 / Bootstrap 5 Templates
├── docs/                # ERD Diagram, SRS & API Documentation
├── .env.example         # Environment Variable Template
├── database_seed.sql    # Sample Cohort Seed Data
└── README.md
