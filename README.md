# Student Management System

A Django-based student, course, and enrollment manager with a responsive Bootstrap interface. MySQL Community Server is the default database; Django ORM and migrations create and maintain the schema.

## Features

- Login-protected dashboard with live student, course, and enrollment totals.
- Student registration, searchable directory, profile, edit, and confirmed deletion.
- Course catalog with search, editing, deletion, and course roster view.
- Student-course enrollment creation, status updates, duplicate prevention, and deletion.
- Django admin site and repeatable sample-data command.
- Responsive navigation and forms for desktop and mobile.

## Requirements

- Python 3.10 or newer
- MySQL Community Server 8.x (for the intended production/local database)
- MySQL Workbench (optional; useful for inspecting the database)

## Setup on Windows

Run commands from the project directory in PowerShell.

1. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

3. Create the database in MySQL Workbench or a MySQL client:

   ```sql
   CREATE DATABASE student_management
     CHARACTER SET utf8mb4
     COLLATE utf8mb4_unicode_ci;
   ```

   The database account in `.env` must have permission to create/alter tables in this database. Never commit your `.env` file.

4. Copy `.env.example` to `.env` and set your own database password and a random Django secret key:

   ```powershell
   Copy-Item .env.example .env
   ```

   Edit `.env` and set `DB_PASSWORD`. The application does not contain a hardcoded database password. Set `DJANGO_DEBUG=False` and configure a strong secret key/allowed hosts for deployment.

5. Apply Django migrations and create an administrator:

   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

   Enter the administrator username, email, and password when prompted. This creates the login used by the application and Django admin.

6. (Optional) Add sample records:

   ```powershell
   python manage.py seed_demo
   ```

   Running the command again does not duplicate its sample students, courses, or enrollment.

7. Start the development server and open http://127.0.0.1:8000/:

   ```powershell
   python manage.py runserver
   ```

## SQLite for a quick local check

To run without MySQL during development, change `.env` to `DB_ENGINE=sqlite`, then run migrations and create a superuser as above. MySQL remains the default configuration. Do not use SQLite as a substitute if MySQL is a deployment requirement.

## Useful URLs and commands

- `/` — authenticated dashboard
- `/accounts/login/` — sign in
- `/students/` — student directory
- `/courses/` — course catalog and course rosters
- `/enrollments/` — enrollment management
- `/admin/` — Django admin
- `python manage.py check` — configuration checks
- `python manage.py makemigrations` — generate model migrations when models change
- `python manage.py migrate` — apply migrations

The app's own forms and lists require an authenticated account. Use the `createsuperuser` account to sign in. The login URL is intentionally not provisioned with a default password.

## Project layout

```text
config/                 Django settings, root URLs, ASGI and WSGI
core/                   Models, forms, views, URLs, admin and sample-data command
templates/core/         Shared layout and application pages
templates/registration/ Login page
static/css/             Responsive application styles
static/js/              Navigation behavior
manage.py               Django management entry point
requirements.txt        Python dependencies
.env.example            Safe environment-variable template
```
