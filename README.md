# EduManage Pro — Student Management System

A Django + DRF backend for a multi-role school management platform
(Super Admin, Admin, Teacher, Student, Parent).

> **Honest scope note:** the original spec asked for the *entire*
> platform — 11 modules, 5 dashboards, fee payments, library, PDF/Excel
> reporting, 80%+ test coverage, full Docker/Nginx/CI — in one pass.
> That's a multi-week build, not a single generation. This repo is
> **Phase 1**: a real, runnable foundation covering auth, RBAC, students,
> teachers, classes/subjects, and attendance, built the way the rest of
> the system should be built on top of. See **Roadmap** below for what's
> next.

## What's implemented (Phase 1)

| Module | Status |
|---|---|
| Custom JWT auth, role-based User model (5 roles) | ✅ |
| RBAC permission classes shared across apps | ✅ |
| Students — full CRUD, search/filter/ordering, CSV export, self-service `/me/` | ✅ |
| Teachers — full CRUD, admin-provisioned login | ✅ |
| Academics — Classes & Subjects, capacity tracking | ✅ |
| Attendance — daily marking, bulk class mark, per-student % report | ✅ |
| Swagger API docs (`/api/docs/`) | ✅ |
| Docker Compose (app, MySQL, Redis, Celery worker, Nginx) | ✅ |
| CI (GitHub Actions: lint + pytest) | ✅ |
| pytest test suite (students module) | ✅ — extend per-module as you go |

## Not yet built (Phase 2+)

- Exams (marks entry, grading, rank generation)
- Fees (payment gateway integration, receipts, due alerts)
- Library management
- Timetable management
- Assignments (submission tracking, file upload)
- Notifications (email/SMS, Celery tasks)
- Dashboards & Chart.js widgets (this is a backend-first build; React/Bootstrap frontend is a separate deliverable)
- PDF/Excel report generation
- Email verification / password reset flows
- Super Admin multi-school management

Each of these slots into the same pattern already established: a Django
app under the project root, `models.py` → `serializers.py` → `views.py`
(ViewSet) → `urls.py` (DRF router) → `admin.py`, registered in
`INSTALLED_APPS` and `config/urls.py`. Tell me which one to build next
and I'll do it to the same standard as what's here.

## Tech stack

Python 3.13, Django 5, DRF, SimpleJWT, MySQL, Celery + Redis (wired,
tasks land with Notifications), Docker Compose, Nginx, Gunicorn, pytest.

## Project structure

```
edumanage_pro/
├── config/              # settings, urls, wsgi/asgi, celery app
├── accounts/            # custom User, JWT auth, RBAC permissions
├── students/            # Student CRUD API
├── teachers/            # Teacher CRUD API
├── academics/           # Classes & Subjects
├── attendance/          # Attendance marking & reports
├── docker/Dockerfile
├── nginx/nginx.conf
├── docker-compose.yml
├── .github/workflows/ci.yml
├── pytest.ini
└── requirements.txt
```

## Local setup (without Docker)

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # edit values; leave DB_HOST blank to use SQLite for quick local dev
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Local setup (Docker)

```bash
cp .env.example .env          # fill in real secrets; set DB_HOST=db
docker compose up --build
# App:    http://localhost:8000
# Nginx:  http://localhost
# Docs:   http://localhost:8000/api/docs/
```

## Running tests

```bash
pytest                # runs the suite with coverage (see pytest.ini)
```

## Key API endpoints

| Endpoint | Notes |
|---|---|
| `POST /api/auth/register/` | Self-signup (Student/Teacher/Parent only) |
| `POST /api/auth/login/` | Returns JWT access + refresh, role embedded in token |
| `POST /api/auth/refresh/` | Refresh access token |
| `GET/PATCH /api/auth/profile/` | Logged-in user's own profile |
| `GET/POST /api/students/` | List/create (Admin); search via `?search=`, filter via `?school_class=`, `?gender=`, `?min_age=` etc. |
| `GET /api/students/me/` | Student's own record |
| `GET /api/students/my-children/` | Parent's children |
| `GET /api/students/export/` | CSV export of filtered list (Admin) |
| `GET/POST /api/teachers/` | List/create (Admin) |
| `GET /api/teachers/me/` | Teacher's own profile |
| `GET/POST /api/academics/classes/` | Classes |
| `GET/POST /api/academics/subjects/` | Subjects |
| `GET/POST /api/attendance/` | Attendance records (Admin/Teacher) |
| `POST /api/attendance/bulk-mark/` | Mark a whole class for one date |
| `GET /api/attendance/report/<student_id>/` | Attendance % breakdown |
| `/api/docs/` | Swagger UI |

## Security notes already in place

JWT auth with rotation + blacklist on refresh, role-based permission
classes on every viewset, password validators, DRF throttling
(user/anon rates), CORS locked to an explicit allow-list outside DEBUG,
HSTS/SSL-redirect/secure-cookies auto-enabled when `DEBUG=False`.
Django's ORM parameterizes all queries (SQL injection isn't a manual
concern here); template auto-escaping covers XSS for any server-rendered
pages added later.
