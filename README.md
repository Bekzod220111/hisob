# HISOB

Family finance management platform: Django, DRF, PostgreSQL, plain HTML/CSS/JS.

## Run locally

Requirements: Python 3.10+, PostgreSQL 14+.

### 1. Virtual environment

    python -m venv .venv
    source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
    pip install -r requirements.txt

### 2. Database

Open `psql` as the postgres superuser (`sudo -u postgres psql` on Linux,
`psql -U postgres` on Windows/macOS installers) and run:

    CREATE USER hisob_user WITH PASSWORD 'your-password';
    CREATE DATABASE hisob OWNER hisob_user;
    ALTER USER hisob_user CREATEDB;   -- lets `manage.py test` create a test database

### 3. Environment variables

    cp .env.example .env             # Windows: copy .env.example .env
    python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"

Put the printed key in `SECRET_KEY` (wrap it in single quotes) and set `DB_PASSWORD`.

### 4. Migrate and start

    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Open http://127.0.0.1:8000/ and http://127.0.0.1:8000/admin/
