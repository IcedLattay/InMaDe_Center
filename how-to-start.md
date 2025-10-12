---

# 🪟 IMDC Management System — Quick Setup (Windows)

This short guide helps you **set up and run the project** fast using `venv`.

---

## 1. Clone the Repository 📂

```bash
git clone https://github.com/Kintoyyy/IMDC-Management-System.git
cd IMDC-Management-System
```

---

## 2. Create & Activate Virtual Environment 💻

```bash
python -m venv venv
venv\Scripts\activate
```

---

## 3. Install Requirements 📦

```bash
pip install -r requirements.txt
```

---

## 4. Setup Supabase 🔧

Follow the instructions here:
👉 [how-to-db.md](./how-to-db.md)

Make sure your **`.env`** file has the correct Supabase credentials and database URL.

---

## 5. Run Migrations 🧱

```bash
python manage.py migrate
```

---

## 6. Run the Server 🚀

```bash
python manage.py runserver
```

Open the app in your browser:
👉 [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

✅ Done! You’re now running the IMDC Management System locally.
