# Automated Internship & Capstone Tracking System (OJT Manager)

**Live Demo:** [https://ojtflow.onrender.com](https://ojtflow.onrender.com) *(Note: Hosted on Render's free tier—initial page load may take 30–50 seconds while the server wakes up.)*

A centralized web portal for tracking student OJT hours, daily progress logs, document submissions, and faculty supervisor evaluations.

---

## Key Roles & Features

* **Student Trainee**
  * Log daily tasks and clock-in/clock-out shift timestamps.
  * Upload weekly PDF accomplishment reports.
  * Track rendered hours with a live completion percentage progress bar.

* **Faculty Advisor / OJT Instructor**
  * Review and approve student daily logs and rendered hours.
  * Grade milestone evaluations and monitor cohort progress.
  * Filter trainees by risk status (`On Track`, `Needs Attention`, `At Risk`) via dynamic AJAX tables.

---

## Technical Highlights

* **Backend & Database:** Python, Django, MySQL (TiDB Cloud), Gunicorn, and WhiteNoise.
* **Data Integrity & Security:** Secure PDF file upload validation (MIME-type verification and file size limits) and automated hour aggregation via Django ORM queries.

---

## Demo Accounts

All seeded accounts use the password **`Password123!`**:

| Role | Username | Password |
| :--- | :--- | :--- |
| **OJT Instructor** | `lyca.juromay` | `Password123!` |
| **Student Trainee** | `hannah.famador` *(or any seeded `firstname.lastname`)* | `Password123!` |

---

## Local Setup

1. Clone the repository and navigate to the project root:
   ```bash
   git clone [https://github.com/hkfamador/OJTFLOW.git](https://github.com/hkfamador/OJTFLOW.git)
   cd OJTFLOW/WebDesign_FinalProject/project-root
