# FreshBatch...
is a local surplus baked goods microsharing platform built using Django and PostgreSQL.

## Live Deployment
- **Deployed Application:** https://freshbatch-cemanes-kristfel-g7.onrender.com
- **GitHub Repository:** https://github.com/kfc-emanes/FreshBatch-Cemanes-KristFel-G7

## Test Accounts (These are found in my Supabase)
Format: username / password
- **Consumer:** `archibald` / `conkers123`
- **Bakery Owner:** `bakerer` / `imakebread!`

## Deployment Steps (Render + Supabase)
1. **Database Setup (Supabase):** Created a hosted PostgreSQL database on Supabase and copied the connection pooler URL (`DATABASE_URL`) with SSL enabled (`DB_SSL_REQUIRE=True`).

2. **Production Configuration:** Configured `freshbatch_config/settings.py` to load `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and `DATABASE_URL` from environment variables, enabled `WhiteNoise` (`CompressedManifestStaticFilesStorage`) for static files, and included `gunicorn` in `requirements.txt`.

3. **Web Service Setup (Render):** Connected the public GitHub repository (`main` branch) to a Render Web Service with:
   - **Root Directory:** `freshbatch_django`
   - **Build Command:** `pip install -r ../requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
   - **Start Command:** `gunicorn freshbatch_config.wsgi:application`

4. **Environment Variables & Verification:** Set `DEBUG=False`, `SECRET_KEY`, `DATABASE_URL`, `DB_SSL_REQUIRE=True`, `ALLOWED_HOSTS=freshbatch-cemanes-kristfel-g7.onrender.com`, and `CSRF_TRUSTED_ORIGINS=https://freshbatch-cemanes-kristfel-g7.onrender.com` on Render, then verified HTTPS access, role-based dashboards, and custom `404` handling in an Incognito window.

## Prerequisites
- Python 3.12+
- PostgreSQL database (Supabase or local PostgreSQL instance)

## Setup & Running Locally

1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone https://github.com/kfc-emanes/FreshBatch-Cemanes-KristFel-G7.git
   cd FreshBatch-Cemanes-KristFel-G7
   py -m venv .venv
   ```

2. **Activate the virtual environment and install dependencies:**
   - **Windows (Command Prompt):**
     ```cmd
     .venv\Scripts\activate
     pip install -r requirements.txt
     ```
   - **Windows (Git Bash) / macOS / Linux:**
     ```bash
     source .venv/Scripts/activate
     pip install -r requirements.txt
     ```

3. **Configure environment variables:**
   Create a `.env` file inside `freshbatch_django/` (next to `manage.py`) with your database connection string:
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   DB_SSL_REQUIRE=False
   DATABASE_URL=postgresql://USER:PASSWORD@HOST:PORT/DB_NAME
   ```

4. **Apply database migrations and start the development server:**
   ```bash
   cd freshbatch_django
   python manage.py migrate
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` in your browser or as shown in the terminal.

## Running Automated Tests

The test uses an isolated in-memory SQLite database automatically when `test` is invoked, so it will not modify your configured `DATABASE_URL`:

```bash
cd freshbatch_django
python manage.py test
```