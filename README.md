# ClinicCare — Flask Patient Record System

A Flask + MySQL clinic management starter with responsive Bootstrap UI, CRUD workflows, authentication, CSRF protection, and role-based access control.

## Roles and permissions

| Feature | Admin | Clerk | Doctor |
|---|---:|---:|---:|
| Dashboard | Yes | Yes | Yes |
| View patients | Yes | Yes | Yes |
| Create/edit/delete patients | Yes | Yes | No |
| View/manage appointments | Yes | Yes | View only |
| View/create/edit medical records | Yes | No | Yes |
| Delete medical records | Yes | No | No |
| Manage staff accounts and roles | Yes | No | No |\n| Delete staff accounts (not self / not last active admin) | Yes | No | No |

Public registration always creates a **Clerk** account. This is intentional: users must not be able to self-assign administrator or doctor privileges. An administrator creates Doctor/Admin accounts from **Staff accounts**.


## XAMPP setup (Windows)

XAMPP's **MySQL** control-panel module is MariaDB in current XAMPP releases. The application uses SQLAlchemy with PyMySQL, which can connect to this MariaDB service using the `mysql+pymysql://` URL.

1. Open XAMPP Control Panel and start **MySQL**. Start **Apache** only if you want to use phpMyAdmin.
2. Open `http://localhost/phpmyadmin`.
3. Select the **SQL** tab and run:

```sql
CREATE DATABASE clinic_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'clinic_user'@'localhost'
  IDENTIFIED BY 'Use-A-Strong-Password-Here';

GRANT ALL PRIVILEGES ON clinic_db.*
  TO 'clinic_user'@'localhost';

FLUSH PRIVILEGES;
```

If the account already exists, use `ALTER USER` to change its password rather than running `CREATE USER` again. Keep the password consistent with `.env`.

4. Copy `.env.example` to `.env` in the project root and set:

```env
SECRET_KEY=put-a-long-random-value-here
DATABASE_URL=mysql+pymysql://clinic_user:Use-A-Strong-Password-Here@127.0.0.1:3306/clinic_db?charset=utf8mb4
COOKIE_SECURE=0
```

If your XAMPP MariaDB uses a port other than `3306`, replace `3306` with the port shown in XAMPP's MySQL configuration. URL-encode special characters in the database password (or use a simpler strong password for this local development account).

5. In VS Code's terminal, from the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database tables created.')"
flask --app app create-admin
python app.py
```

6. Browse to `http://127.0.0.1:5000`. phpMyAdmin is for managing the database; the Flask website runs on its own development server.

**Do not use the XAMPP `root` account with an empty password for an internet-facing or production deployment.** Create a dedicated database user as above. XAMPP is suitable for local development, not a production hosting configuration.

## Course-project database requirements

The database design is exactly five tables: `users`, `patients`, `appointments`,
`medical_records`, and `clinic_services`. Every table has at least 10 columns,
primary keys, and appropriate foreign-key relationships. Naming uses `snake_case`.
Use `schema.sql` to create the schema, then run `python seed_demo.py` to insert
10 synthetic sample rows per table (within the required 10–15 range).

The sample accounts use the password `ClinicDemo!2026`; usernames are
`demo_staff_1` through `demo_staff_10`. The first account is an administrator.
These are classroom-only credentials and must be changed/removed before any real use.

**Important:** `db.create_all()` creates missing tables but does not alter existing
tables. For this revised schema, use a fresh empty `clinic_db` database or apply
proper migrations before running the revised application.

## Admin account deletion

In **Staff accounts**, administrators can permanently delete another staff account.
The currently signed-in administrator cannot delete their own account, and the
last active administrator is protected. Medical records remain in the database:
their `author_id` is set to `NULL`, and appointments assigned to the deleted doctor
have `assigned_doctor_id` set to `NULL`. Deletion is a CSRF-protected POST action
with a confirmation prompt.

## 1. Requirements

- Python 3.10+
- MySQL Server 8.0+ (or compatible MariaDB)
- MySQL Workbench is optional
- VS Code is optional

## 2. Create the MySQL database

Run in MySQL Workbench or the MySQL CLI:

```sql
CREATE DATABASE clinic_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'clinic_user'@'localhost' IDENTIFIED BY 'Use-A-Strong-Password-Here';
GRANT ALL PRIVILEGES ON clinic_db.* TO 'clinic_user'@'localhost';
FLUSH PRIVILEGES;
```

If your MySQL server is remote or your app connects from another host, configure the appropriate MySQL account host instead of `localhost`.

## 3. Install and configure

Open this project folder in VS Code. In the terminal:

**Windows PowerShell**
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` with a unique secret and your MySQL credentials. Example:

```env
SECRET_KEY=put-a-long-random-value-here
DATABASE_URL=mysql+pymysql://clinic_user:Use-A-Strong-Password-Here@127.0.0.1:3306/clinic_db?charset=utf8mb4
COOKIE_SECURE=0
```

For production behind HTTPS, set `COOKIE_SECURE=1`. Keep `.env` private and never commit it.

## 4. Initialize tables and create the first administrator

```powershell
flask --app app db-create
```

The project uses SQLAlchemy `create_all()` for a straightforward initial setup. To enable this command, use the included Python shell snippet instead:

```powershell
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database tables created.')"
flask --app app create-admin
```

Follow the prompts to create the first administrator. Do not expose the admin credentials or allow public registration to assign elevated roles.

## 5. Run

```powershell
python app.py
```

Open http://127.0.0.1:5000

## 6. Workflow

1. Sign in with the administrator account created in the CLI.
2. Open **Staff accounts** and create doctor and clerk accounts as required.
3. Staff may also register from the login screen; self-registration is always Clerk.
4. Add patients, appointments, and clinical records according to role permissions.

## 7. Project structure

```text
Clinic Patient Record System/
├── app.py
├── config.py
├── models/
│   ├── __init__.py
│   ├── user.py
│   ├── patient.py
│   ├── appointment.py
│   └── medical_record.py
├── templates/
│   ├── base.html, login.html, register.html, dashboard.html
│   ├── patients/
│   ├── appointments/
│   ├── records/
│   ├── users/
│   └── errors/
├── static/css/style.css
├── static/js/app.js
├── requirements.txt
└── .env.example
```

## Security and deployment notes

- Passwords are stored as Werkzeug password hashes, never plaintext.
- CSRF protection is enabled for forms.
- Server-side role checks protect routes; hiding buttons is not the security boundary.
- The app uses environment-based secrets and a MySQL connection with `pool_pre_ping`.
- Use HTTPS, a production WSGI server, backups, least-privilege database credentials, and a strong `SECRET_KEY` in production.
- Clinic records are sensitive personal/health information. Restrict access, log access and changes, define retention and backup policies, and obtain appropriate privacy/security review before using real patient data. This starter is not a certification of compliance with the Philippine Data Privacy Act or health-sector requirements.
- Before deploying to production, add database migrations (e.g. Flask-Migrate/Alembic), audit logging, password reset and change flows, login rate limiting, account lockout, and automated tests.

## Database creation command

For convenience, use the one-liner above to create the initial tables. `db.create_all()` creates missing tables but does not migrate existing table structures.
