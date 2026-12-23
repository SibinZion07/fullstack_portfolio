from contextlib import asynccontextmanager
import os
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.auth import TOKEN_TTL_SECONDS, create_admin_token, require_admin, verify_admin_password
from app.database import BASE_DIR, Base, SessionLocal, engine, get_db
from app.models import (
    AcademicGoal,
    AreaOfInterest,
    CertificationItem,
    ContactMessage,
    EducationItem,
    FeaturedProject,
    InternshipItem,
    PortfolioProfile,
    SkillCategory,
)
from app.schemas import (
    CertificationIn,
    CertificationOut,
    ContactMessageIn,
    ContactMessageOut,
    EducationIn,
    EducationOut,
    GoalIn,
    GoalOut,
    InterestIn,
    InterestOut,
    InternshipIn,
    InternshipOut,
    LoginRequest,
    ProfileOut,
    ProfileUpdate,
    ProjectIn,
    ProjectOut,
    ReadStatusUpdate,
    SkillCategoryIn,
    SkillCategoryOut,
    TokenResponse,
)
from app.seed import seed_initial_portfolio


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_initial_portfolio(db)
    yield


app = FastAPI(
    title="Sibin Zion C Portfolio API",
    version="1.0.0",
    lifespan=lifespan,
)

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "*").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_or_404(db: Session, model, item_id: int, label: str):
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail=f"{label} not found.")
    return item


@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    dialect = engine.dialect.name
    return {"status": "ok", "database": dialect}


@app.get("/api/portfolio")
def get_portfolio(db: Session = Depends(get_db)):
    profile = db.scalar(select(PortfolioProfile).limit(1))
    goals = db.scalars(select(AcademicGoal).order_by(AcademicGoal.sort_order, AcademicGoal.id)).all()
    education = db.scalars(select(EducationItem).order_by(EducationItem.sort_order, EducationItem.id)).all()
    interests = db.scalars(select(AreaOfInterest).order_by(AreaOfInterest.sort_order, AreaOfInterest.id)).all()
    projects = db.scalars(select(FeaturedProject).order_by(FeaturedProject.sort_order, FeaturedProject.id)).all()
    skills = db.scalars(select(SkillCategory).order_by(SkillCategory.sort_order, SkillCategory.id)).all()
    internships = db.scalars(select(InternshipItem).order_by(InternshipItem.sort_order, InternshipItem.id)).all()
    certifications = db.scalars(select(CertificationItem).order_by(CertificationItem.sort_order, CertificationItem.id)).all()

    return {
        "profile": ProfileOut.model_validate(profile) if profile else None,
        "goals": [GoalOut.model_validate(g) for g in goals],
        "education": [EducationOut.model_validate(e) for e in education],
        "interests": [InterestOut.model_validate(i) for i in interests],
        "projects": [ProjectOut.model_validate(p) for p in projects],
        "skills": [SkillCategoryOut.model_validate(s) for s in skills],
        "internships": [InternshipOut.model_validate(n) for n in internships],
        "certifications": [CertificationOut.model_validate(c) for c in certifications],
    }


@app.post("/api/visit")
def record_visit(db: Session = Depends(get_db)):
    profile = db.scalar(select(PortfolioProfile).limit(1))
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found.")
    profile.visitor_count += 1
    db.commit()
    db.refresh(profile)
    return {"visitor_count": profile.visitor_count}


@app.post("/api/projects/{project_id}/view")
def record_project_view(project_id: int, db: Session = Depends(get_db)):
    project = _get_or_404(db, FeaturedProject, project_id, "Project")
    project.views_count += 1
    db.commit()
    db.refresh(project)
    return {"id": project.id, "views_count": project.views_count}


@app.post("/api/contact", response_model=ContactMessageOut, status_code=status.HTTP_201_CREATED)
def submit_contact_message(payload: ContactMessageIn, db: Session = Depends(get_db)):
    msg = ContactMessage(**payload.model_dump())
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


# ---------------- Admin Authentication & Management ----------------


@app.post("/api/admin/login", response_model=TokenResponse)
def admin_login(payload: LoginRequest):
    if not verify_admin_password(payload.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect admin password.",
        )
    return TokenResponse(
        access_token=create_admin_token(),
        expires_in_seconds=TOKEN_TTL_SECONDS,
    )


@app.put("/api/admin/profile", response_model=ProfileOut)
def update_profile(
    payload: ProfileUpdate,
    _admin: str = Depends(require_admin),
    db: Session = Depends(get_db),
):
    profile = db.scalar(select(PortfolioProfile).limit(1))
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found.")
    for field, value in payload.model_dump().items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


def _register_crud_routes(path_prefix: str, model, schema_in, schema_out, label: str):
    @app.post(path_prefix, response_model=schema_out, status_code=status.HTTP_201_CREATED)
    def create_item(
        payload: schema_in,
        _admin: str = Depends(require_admin),
        db: Session = Depends(get_db),
    ):
        item = model(**payload.model_dump())
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @app.put(f"{path_prefix}/{{item_id}}", response_model=schema_out)
    def update_item(
        item_id: int,
        payload: schema_in,
        _admin: str = Depends(require_admin),
        db: Session = Depends(get_db),
    ):
        item = _get_or_404(db, model, item_id, label)
        for field, value in payload.model_dump().items():
            setattr(item, field, value)
        db.commit()
        db.refresh(item)
        return item

    @app.delete(f"{path_prefix}/{{item_id}}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_item(
        item_id: int,
        _admin: str = Depends(require_admin),
        db: Session = Depends(get_db),
    ):
        item = _get_or_404(db, model, item_id, label)
        db.delete(item)
        db.commit()
        return None


_register_crud_routes("/api/admin/goals", AcademicGoal, GoalIn, GoalOut, "Academic goal")
_register_crud_routes("/api/admin/education", EducationItem, EducationIn, EducationOut, "Education item")
_register_crud_routes("/api/admin/interests", AreaOfInterest, InterestIn, InterestOut, "Area of interest")
_register_crud_routes("/api/admin/projects", FeaturedProject, ProjectIn, ProjectOut, "Project")
_register_crud_routes("/api/admin/skills", SkillCategory, SkillCategoryIn, SkillCategoryOut, "Skill category")
_register_crud_routes("/api/admin/internships", InternshipItem, InternshipIn, InternshipOut, "Internship")
_register_crud_routes("/api/admin/certifications", CertificationItem, CertificationIn, CertificationOut, "Certification")


@app.get("/api/admin/messages", response_model=list[ContactMessageOut])
def list_messages(_admin: str = Depends(require_admin), db: Session = Depends(get_db)):
    return db.scalars(select(ContactMessage).order_by(ContactMessage.created_at.desc())).all()


@app.patch("/api/admin/messages/{message_id}/read", response_model=ContactMessageOut)
def mark_message_read(
    message_id: int,
    payload: ReadStatusUpdate,
    _admin: str = Depends(require_admin),
    db: Session = Depends(get_db),
):
    msg = _get_or_404(db, ContactMessage, message_id, "Message")
    msg.is_read = bool(payload.is_read)
    db.commit()
    db.refresh(msg)
    return msg


@app.delete("/api/admin/messages/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_message(
    message_id: int,
    _admin: str = Depends(require_admin),
    db: Session = Depends(get_db),
):
    msg = _get_or_404(db, ContactMessage, message_id, "Message")
    db.delete(msg)
    db.commit()
    return None


# ---------------- Static Frontend Serving ----------------

ASSETS_DIR = BASE_DIR / "assets"
if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")


@app.get("/", include_in_schema=False)
def serve_index():
    return FileResponse(Path(BASE_DIR / "index.html"))


@app.get("/index.html", include_in_schema=False)
def serve_index_file():
    return FileResponse(Path(BASE_DIR / "index.html"))


@app.get("/styles.css", include_in_schema=False)
def serve_styles():
    return FileResponse(Path(BASE_DIR / "styles.css"))


@app.get("/app.js", include_in_schema=False)
def serve_app_js():
    return FileResponse(Path(BASE_DIR / "app.js"))


@app.get("/admin", include_in_schema=False)
@app.get("/admin.html", include_in_schema=False)
def serve_admin():
    return FileResponse(Path(BASE_DIR / "admin.html"))
