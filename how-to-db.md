## 🧩 IMDC Management System — Developer Setup Guide

This guide will help you get started after cloning the project, manage migrations properly, and follow best practices when modifying database structures.

---

### 🚀 1. After Cloning the Project

```bash
git clone https://github.com/Kintoyyy/IMDC-Management-System
cd IMDC-Management-System
```

#### Install dependencies

Make sure you have **Python 3.10+** and **pip** installed.

```bash
pip install -r requirements.txt
```

#### ⚙️ Setup Environment Variables (`.env`)

If not yet present, create your `.env` file:

```bash
cp .env.example .env
```

Then edit `.env` with your database credentials and other environment settings.

---

#### 🗄️ Configure Supabase Database

This project uses **Supabase PostgreSQL** as the main database.
Follow these steps to connect:

1. **Open Supabase** and create a new project.
2. Navigate to the **“Connect”** section.
   ![](./docs/db-setup-1.png)
3. Under **“Connection string”**, choose **Session Pooler**.
   ![](./docs/db-setup-2.png)
4. Copy the connection string and paste it into your `.env` file:
   ![](./docs/db-setup-3.png)

Your `.env` file should look like this (example):

```env
DATABASE_URL=postgresql://<username>:<password>@<host>:6543/postgres
DEBUG=True
SECRET_KEY=your-secret-key
```

---

#### Run initial setup

```bash
python manage.py makemigrations main
python manage.py migrate main
```

> ⚠️ **Tip:** If you get errors like `relation "auth_user" does not exist` or `django_content_type already exists`, see **Section 7: Troubleshooting** below.

---

### 🧱 2. Migration Structure Overview

This project uses **manual migrations** for creating and populating key tables (`auth_user`, `auth_permission`, etc).

Order of execution:

| Migration File                    | Purpose                            |
| --------------------------------- | ---------------------------------- |
| `0001_create_auth_user.py`        | Creates `auth_user` table          |
| `0002_insert_auth_user_data.py`   | Inserts sample users               |
| `0003_create_auth_permission.py`  | Creates `auth_permission` table    |
| `0004_insert_auth_permissions.py` | Inserts default permission records |

---

### ⚙️ 3. Running Migrations

Apply all migrations:

```bash
python manage.py migrate main
```

Rollback to a specific migration:

```bash
python manage.py migrate main 0002
```

Redo the last migration:

```bash
python manage.py migrate main zero
python manage.py migrate main
```

Check current migration state:

```bash
python manage.py showmigrations
```

> ⚡ **Important:** Use `--fake-initial` if Django complains about existing tables:

```bash
python manage.py migrate --fake-initial
```

This tells Django to mark initial migrations as applied if the tables already exist.

---

### 🧩 4. Creating a New Migration

When you make model changes or want to add new static data:

#### (a) Generate migration

```bash
python manage.py makemigrations main
```

#### (b) Apply migration

```bash
python manage.py migrate main
```

#### (c) If you need custom data

Create a manual file like:

```bash
main/migrations/000X_insert_something.py
```

Use:

```python
from django.db import migrations

def seed_data(apps, schema_editor):
    Model = apps.get_model('main', 'YourModel')
    Model.objects.create(...)

class Migration(migrations.Migration):
    dependencies = [('main', '000X_previous_migration')]
    operations = [migrations.RunPython(seed_data)]
```

---

### 🧠 5. Important Tips and "Don’t Do This"

#### ✅ DO:

* Always use **`apps.get_model()`** in migrations (never import models directly).
* Commit both `.py` migration files and database changes.
* Keep migration filenames in numeric order (`0001`, `0002`, etc.).
* Run `python manage.py showmigrations` to confirm the migration plan.
* Use `--fake-initial` when reusing an existing database to avoid `DuplicateTable` errors.

#### 🚫 DON’T:

* Don’t manually edit migration dependencies unless necessary.
* Don’t import models directly inside migrations:

  ```python
  ❌ from main.models import User
  ✅ from django.db import migrations; apps.get_model('main', 'User')
  ```
* Don’t apply partial migrations — always let Django manage order.
* Don’t drop tables manually through SQL unless you know the impact.

---

### ⚡ 6. Quick Commands Reference

| Command                                   | Description                                         |
| ----------------------------------------- | --------------------------------------------------- |
| `python manage.py runserver`              | Start the dev server                                |
| `python manage.py makemigrations main`    | Detect model changes                                |
| `python manage.py migrate main`           | Apply migrations                                    |
| `python manage.py showmigrations`         | View applied migrations                             |
| `python manage.py sqlmigrate main 0004`   | Preview SQL before running migration                |
| `python manage.py createsuperuser`        | Create an admin user                                |
| `python manage.py dbshell`                | Open DB shell (if supported)                        |
| `python manage.py migrate --fake-initial` | Mark initial migrations applied without running SQL |

---

### 🧩 7. Troubleshooting

**Error: `relation "auth_user" does not exist`**

* Run all Django auth migrations:

```bash
python manage.py migrate auth --fake-initial
python manage.py migrate contenttypes --fake-initial
python manage.py migrate
```

* If using a custom user model, make sure `AUTH_USER_MODEL = 'main.User'` is in `settings.py`.

**Error: `DuplicateTable / django_content_type already exists`**

* Use the `--fake-initial` flag when migrating:

```bash
python manage.py migrate --fake-initial
```

* Or, in development, reset your DB:

```bash
dropdb imdc_db
createdb imdc_db
python manage.py migrate
```

**Error: `NodeNotFoundError` or `LookupError`**

* Check if migration dependencies reference the correct app label (`'main'`) and that the app is in `INSTALLED_APPS`.

---

### 🪄 8. Developer Tips

* Keep migrations atomic — create one for schema, one for data.
* Use consistent timestamps or naming for easier tracking.
* For testing migrations:

```bash
python manage.py migrate main zero
python manage.py migrate main
```

* For database resets (dev only):

```bash
python manage.py flush
```

---

### 🧾 Summary

✅ **Clone → Install → Configure → Migrate → Run**
This ensures a clean, reversible, and maintainable database setup for your Django project.

htt