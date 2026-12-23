import os
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

TEST_DB_PATH = Path(__file__).resolve().parent / "test_portfolio.db"


@pytest.fixture(scope="module")
def client():
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()

    os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH.as_posix()}"
    os.environ["ADMIN_PASSWORD"] = "test-secret-pass"
    os.environ["JWT_SECRET"] = "test-jwt-secret-key-for-ci-32bytes-minimum"

    # Import after env vars are configured so database engine targets test DB
    from app.database import Base, build_engine
    import app.database as db_mod
    import app.main as main_mod
    from sqlalchemy.orm import sessionmaker

    test_engine = build_engine(os.environ["DATABASE_URL"])
    db_mod.engine = test_engine
    db_mod.SessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine, future=True
    )
    main_mod.engine = test_engine
    main_mod.SessionLocal = db_mod.SessionLocal

    Base.metadata.create_all(bind=test_engine)

    with TestClient(main_mod.app) as test_client:
        yield test_client

    test_engine.dispose()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


def test_health_and_seeded_portfolio(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    portfolio = client.get("/api/portfolio")
    assert portfolio.status_code == 200
    data = portfolio.json()
    assert data["profile"]["cover_name"] == "Sibin Zion C"
    assert data["profile"]["cgpa"] == "9.26"
    assert len(data["projects"]) == 3
    assert len(data["internships"]) == 4
    assert data["internships"][0]["year"] == "2024"
    assert len(data["certifications"]) == 4


def test_visit_and_project_view_counters(client: TestClient):
    visit_res = client.post("/api/visit")
    assert visit_res.status_code == 200
    assert visit_res.json()["visitor_count"] == 1

    view_res = client.post("/api/projects/1/view")
    assert view_res.status_code == 200
    assert view_res.json()["views_count"] == 1


def test_contact_submission_and_validation(client: TestClient):
    bad = client.post(
        "/api/contact",
        json={"name": "Alex", "email": "not-an-email", "subject": "Hi", "message": "Test"},
    )
    assert bad.status_code == 422

    ok = client.post(
        "/api/contact",
        json={
            "name": "Recruiter",
            "email": "recruiter@company.com",
            "subject": "ML Intern Role",
            "message": "Interested in discussing your ML benchmarking project.",
        },
    )
    assert ok.status_code == 201
    assert ok.json()["is_read"] is False


def test_admin_auth_crud_and_inbox(client: TestClient):
    # Reject unauthenticated access
    assert client.get("/api/admin/messages").status_code == 401

    # Reject wrong password
    bad_login = client.post("/api/admin/login", json={"password": "wrong"})
    assert bad_login.status_code == 401

    # Valid login
    login = client.post("/api/admin/login", json={"password": "test-secret-pass"})
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Read & mark message read
    msgs = client.get("/api/admin/messages", headers=headers).json()
    assert len(msgs) == 1
    msg_id = msgs[0]["id"]
    patched = client.patch(
        f"/api/admin/messages/{msg_id}/read",
        headers=headers,
        json={"is_read": True},
    )
    assert patched.status_code == 200
    assert patched.json()["is_read"] is True

    # Create, update, delete a project
    created = client.post(
        "/api/admin/projects",
        headers=headers,
        json={
            "num_label": "04",
            "title": "Aiven Cloud Portfolio",
            "subtitle": "FastAPI + PostgreSQL",
            "overview": "Full-stack portfolio backed by PostgreSQL.",
            "tech_stack": ["FastAPI", "PostgreSQL", "Render"],
            "methodology": "Built REST APIs with SQLAlchemy and JWT auth.",
            "result": "Deployed dynamically.",
            "github_url": "https://github.com/SibinZion07/portfolio",
            "demo_url": "",
            "sort_order": 4,
        },
    )
    assert created.status_code == 201
    proj_id = created.json()["id"]

    # Verify it appears in public /api/portfolio
    after_create = client.get("/api/portfolio").json()
    assert len(after_create["projects"]) == 4

    deleted = client.delete(f"/api/admin/projects/{proj_id}", headers=headers)
    assert deleted.status_code == 204
    assert len(client.get("/api/portfolio").json()["projects"]) == 3


def test_normalize_aiven_postgres_url():
    from app.database import normalize_database_url

    normalized = normalize_database_url(
        "postgres://avnadmin:secret@pg-123.aivencloud.com:19000/defaultdb"
    )
    assert normalized.startswith("postgresql+psycopg://avnadmin:secret@pg-123.aivencloud.com:19000/defaultdb")
    assert "sslmode=require" in normalized
