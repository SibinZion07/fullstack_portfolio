# Sibin Zion C — Full-Stack Data Science Portfolio

Full-stack portfolio built on the black-and-white tactile paper static site using **FastAPI**, **Aiven PostgreSQL**, and **Render**, while keeping static fallback compatibility for **GitHub Pages**.

## Architecture
- **Frontend**: `index.html`, `styles.css`, `app.js`, `assets/sibin_image.jpeg`, and `admin.html`
- **Backend**: `app/main.py`, `app/models.py`, `app/schemas.py`, `app/auth.py`, `app/database.py`, `app/seed.py`
- **Cloud Database**: Aiven PostgreSQL (`DATABASE_URL` with `sslmode=require`)
- **Deployment**: `render.yaml` for Render Web Service (`uvicorn app.main:app --host 0.0.0.0 --port $PORT`)

## Features
- **Dynamic Portfolio API (`GET /api/portfolio`)**: Serves profile, CGPA, academic goals, education, areas of interest, featured projects, skills, internships, and certifications from PostgreSQL (with static HTML fallback if offline).
- **Contact Form (`POST /api/contact`)**: Stores visitor inquiries directly in PostgreSQL.
- **Analytics (`POST /api/visit`, `POST /api/projects/{id}/view`)**: Tracks total portfolio visits and per-project detail opens.
- **Admin Dashboard (`/admin.html`)**: Password-protected JWT login to edit profile/CGPA, add/edit/delete projects, goals, education, interests, skills, internships, certifications, and read/manage inbox messages.

## Local Development
1. Copy `.env.example` to `.env` and fill in your `DATABASE_URL` (or leave `DATABASE_URL` blank to use local `portfolio.db` SQLite for dev testing) and `ADMIN_PASSWORD`.
2. Install dependencies:
   ```powershell
   py -3 -m pip install -r requirements.txt
   ```
3. Run the FastAPI server:
   ```powershell
   py -3 -m uvicorn app.main:app --reload --port 8000
   ```
4. Open `http://127.0.0.1:8000/` and `http://127.0.0.1:8000/admin.html`.

## Deploy to Render + Aiven PostgreSQL
1. In **Aiven Console**, open your PostgreSQL service and copy the **Service URI** (`postgres://avnadmin:...@....aivencloud.com:<port>/defaultdb?sslmode=require`).
2. Push this repository to GitHub (`git push`).
3. In **Render Dashboard**, click **New + → Blueprint** (or **Web Service**) and connect `SibinZion07/portfolio`.
4. Set environment variables in Render:
   - `DATABASE_URL`: your Aiven PostgreSQL Service URI
   - `ADMIN_PASSWORD`: your chosen admin password
   - `JWT_SECRET`: auto-generated or random secret string
5. Deploy! Render runs `/api/health` and serves your full-stack portfolio + `/admin.html`.
