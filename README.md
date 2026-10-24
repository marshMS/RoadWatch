# RoadWatch
A mobile app of live road map build from citizens photo report with AI verification

## Backend setup

The backend uses PostgreSQL 15 or newer (Django 6.1 does not support older versions).

1. Install and start PostgreSQL, for example on macOS:
   `brew install postgresql@17 && brew services start postgresql@17`
2. Create a database user and database (pick your own password):
   `psql -d postgres -c "CREATE ROLE roadwatch LOGIN CREATEDB PASSWORD 'your-password';" -c "CREATE DATABASE roadwatch OWNER roadwatch;"`
   `CREATEDB` lets the test runner create its own throwaway database.
3. Copy `backend/.env.example` to `backend/.env` and set `DB_PASSWORD`. `backend/.env` is ignored by git.
4. From `backend/`, install packages and create the tables:
   `pip install -r requirements.txt && python manage.py migrate`
5. Optional demo data, then run the server:
   `python manage.py seed_demo_data && python manage.py runserver`

Run the tests with `python manage.py test`.
