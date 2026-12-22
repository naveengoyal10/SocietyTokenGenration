# Christmas Party Manager 2026

Django 5 application for family registration, payment verification, QR tickets, check-in, and Excel reporting for Aros R13 - Life Republic, Pune.

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/login/

## Database

Development uses SQLite by default. Set `DATABASE_URL` to a Neon PostgreSQL connection string for production.

## Deployment

Set `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, and `DATABASE_URL` as environment variables. Run migrations and collect static files:

```text
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn config.wsgi:application
```

Recommended hosts: Railway, Render, or another Python-capable platform. Vercel serverless deployment is possible only with compatible filesystem/static constraints; for reliable ticket PNG/media storage use a persistent host or object storage.

## Workflow

1. Upload XLSX with Flat Number, Family Name, Contact Number, Members, Amount, Payment Status.
2. Preview and confirm import.
3. Verify payments.
4. Generate tickets.
5. Download PNG/ZIP or share public URLs.
6. Open `/checkin/scanner/` on a committee device and scan tickets.

The public ticket route is `/ticket/<UUID>/`. Contact numbers are never displayed on public ticket pages.
