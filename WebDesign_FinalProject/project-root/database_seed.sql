-- ICT 07 Option C: Sample Seed Data (MySQL 8 / MariaDB)
-- Run Django migrations first (`python manage.py migrate`), then execute this script in phpMyAdmin.
-- Demo Password for all seeded accounts: Password123!

INSERT INTO host_organizations (id, name, industry, address, supervisor_name) VALUES
(1, 'USM Information & Communications Technology Office', 'Higher Education IT', 'Kabacan, North Cotabato', 'Engr. Marco Villanueva'),
(2, 'Kidapawan Cloud & Web Solutions', 'Software Engineering', 'Kidapawan City, Cotabato', 'Ms. Andrea Gomez');

INSERT INTO users (id, password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined, role, full_name) VALUES
(1, 'pbkdf2_sha256$600000$seedSaltOJT2026$4Y2X6mB3h0l9+1F0sN9v6qJ7wR5eT8uI2oP4aS6dF8g=', 0, 'prof.reyes', 'Clarissa', 'Reyes', 'creyes@usm.edu.ph', 1, 1, NOW(), 'FACULTY', 'Prof. Clarissa Reyes'),
(2, 'pbkdf2_sha256$600000$seedSaltOJT2026$4Y2X6mB3h0l9+1F0sN9v6qJ7wR5eT8uI2oP4aS6dF8g=', 0, 'hannah.famador', 'Hannah Kaye', 'Famador', 'hksfamador@usm.edu.ph', 0, 1, NOW(), 'STUDENT', 'Hannah Kaye S. Famador'),
(3, 'pbkdf2_sha256$600000$seedSaltOJT2026$4Y2X6mB3h0l9+1F0sN9v6qJ7wR5eT8uI2oP4aS6dF8g=', 0, 'carlos.mendoza', 'Carlos', 'Mendoza', 'cmendoza@usm.edu.ph', 0, 1, NOW(), 'STUDENT', 'Carlos D. Mendoza');

INSERT INTO student_profiles (id, student_number, program, target_hours, advisor_id, organization_id, user_id) VALUES
(1, '2023-00412', 'BS Computer Science', 486.00, 1, 1, 2),
(2, '2023-00489', 'BS Computer Science', 486.00, 1, 2, 3);

INSERT INTO daily_logs (id, log_date, task_summary, hours_rendered, status, advisor_remarks, created_at, reviewed_by_id, student_id) VALUES
(1, '2026-12-01', 'Configured campus network monitoring dashboard and documented VLAN switch ports.', 8.00, 'APPROVED', 'Well documented.', NOW(), 1, 1),
(2, '2026-12-02', 'Built REST API endpoint validation and tested database backup automation scripts.', 8.00, 'APPROVED', 'Verified.', NOW(), 1, 1),
(3, '2026-12-03', 'Assisted faculty portal UI responsiveness testing on mobile viewports.', 8.00, 'PENDING', '', NOW(), NULL, 1),
(4, '2026-12-02', 'Completed initial onboarding and local Docker environment setup.', 6.00, 'APPROVED', 'Good start.', NOW(), 1, 2);
