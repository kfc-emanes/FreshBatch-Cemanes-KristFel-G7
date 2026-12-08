# FreshBatch...
is a local surplus baked goods microsharing platform built using Django and PostgreSQL.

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
   Open `http://127.0.0.1:8000/` in your browser.

## Running Automated Tests

The test uses an isolated in-memory SQLite database automatically when `test` is invoked, so it will not modify your configured `DATABASE_URL`:

```bash
cd freshbatch_django
python manage.py test
```

## Test Accounts (These are found in my Supabase)
Format: username / password
- **Consumer:** `archibald` / `conkers123`
- **Bakery Owner:** `bakerer` / `imakebread!`