# FIXTRACK – Asset Maintenance Management System

FIXTRACK is a web-based asset maintenance management system designed to help institutions report, track, assign, and resolve issues involving damaged or faulty assets.

The system provides a structured workflow that improves accountability, communication, and visibility throughout the maintenance process.

## Key Features

- **Issue Reporting:** Users can report faulty assets and describe the problems encountered.
- **Issue Management:** Supervisors can review, approve, or reject submitted reports.
- **Technician Assignment:** Approved issues can be assigned or reassigned to technicians.
- **Maintenance Tracking:** Technicians can record maintenance activities and update issue progress.
- **Resolution Management:** Technicians can mark issues as resolved after completing maintenance.
- **Notifications:** Users receive notifications about assignments, status updates, resolutions, and overdue issues.
- **Overdue Tracking:** Issues without action for more than seven days can be flagged.
- **Analytics Dashboard:** Provides insights into reported issues, statuses, severity, departments, and technician workloads.
- **Role-Based Access:** Access is managed according to user roles.

## User Roles

- **Reporter:** Submits issues and tracks reported items.
- **Supervisor:** Reviews reports and assigns technicians.
- **Technician:** Handles assigned maintenance tasks and records resolutions.
- **Administrator:** Manages and oversees the system.

## Technology Stack

**Backend**
- Python
- Django
- Django REST Framework
- Django REST Framework Simple JWT

**Frontend**
- React
- Vite
- Axios
- React Router

**Database**
- SQLite (development)

## Project Architecture

FIXTRACK uses a separate frontend and backend architecture.

- Backend: Django REST API
- Frontend: React application

Frontend repository: https://github.com/phelistus003/FIXTRACK-FRONTEND

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/phelistus003/FIXTRACK.git
cd FIXTRACK
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
FIXTRACK_SECRET_KEY=your-generated-secret-key
```

The Django secret key must be kept private and must never be committed to GitHub.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

Backend API: http://127.0.0.1:8000/

Django Admin: http://127.0.0.1:8000/admin/

## API Overview

The API provides endpoints for:

- Authentication and JWT token management
- Departments
- Categories
- Assets
- Issue reports
- Assignments
- Maintenance activities
- Resolutions
- Notifications
- User profiles and technicians
- Analytics

API base URL:

`http://127.0.0.1:8000/api/`

Authentication endpoints:

- `POST /api/token/`
- `POST /api/token/refresh/`

## Maintenance Workflow

1. A reporter submits an issue against an asset.
2. A supervisor reviews and approves or rejects the report.
3. An approved issue is assigned to a technician.
4. The technician records maintenance activities.
5. The technician resolves the issue.
6. The system updates the issue status and notifies relevant users.

## Development Notes

- SQLite is used for local development.
- Configure a production-ready database and environment settings before deployment.
- Set `DEBUG=False` and configure `ALLOWED_HOSTS` for production.
- Never expose secret keys, credentials, or environment files.

## Project Status

FIXTRACK's core backend API and React frontend workflows have been implemented and tested locally.

## Author

Developed as a software engineering project.
