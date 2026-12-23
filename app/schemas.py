from datetime import datetime
import re
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ProfileUpdate(BaseModel):
    cover_name: str = Field(min_length=1, max_length=120)
    cover_tagline: str = Field(min_length=1, max_length=200)
    cover_location: str = Field(min_length=1, max_length=120)
    greeting: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=200)
    about_p1: str = Field(min_length=1)
    about_p2: str = Field(min_length=1)
    image_url: str = Field(min_length=1, max_length=300)
    cgpa: str = Field(min_length=1, max_length=40)
    goals_intro: str = Field(min_length=1, max_length=240)
    interests_intro: str = Field(min_length=1, max_length=240)
    skills_intro: str = Field(min_length=1, max_length=240)
    internships_intro: str = Field(min_length=1, max_length=240)
    contact_note: str = Field(min_length=1, max_length=280)
    email: str = Field(min_length=3, max_length=160)
    linkedin_url: str = Field(min_length=1, max_length=300)
    github_url: str = Field(min_length=1, max_length=300)
    location: str = Field(min_length=1, max_length=120)


class ProfileOut(ProfileUpdate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    visitor_count: int


class GoalIn(BaseModel):
    num_label: str = Field(min_length=1, max_length=16)
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1)
    sort_order: int = 0


class GoalOut(GoalIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class EducationIn(BaseModel):
    degree: str = Field(min_length=1, max_length=200)
    institution: str = Field(min_length=1, max_length=200)
    period: str = Field(min_length=1, max_length=120)
    cgpa: str = Field(min_length=1, max_length=40)
    coursework: list[str] = Field(default_factory=list)
    sort_order: int = 0


class EducationOut(EducationIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class InterestIn(BaseModel):
    num_label: str = Field(min_length=1, max_length=16)
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1)
    sort_order: int = 0


class InterestOut(InterestIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProjectIn(BaseModel):
    num_label: str = Field(min_length=1, max_length=16)
    title: str = Field(min_length=1, max_length=200)
    subtitle: str = Field(min_length=1, max_length=200)
    overview: str = Field(min_length=1)
    tech_stack: list[str] = Field(default_factory=list)
    methodology: str = Field(min_length=1)
    result: str = Field(min_length=1)
    github_url: str = ""
    demo_url: str = ""
    sort_order: int = 0


class ProjectOut(ProjectIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    views_count: int


class SkillCategoryIn(BaseModel):
    category: str = Field(min_length=1, max_length=120)
    skills: list[str] = Field(default_factory=list)
    sort_order: int = 0


class SkillCategoryOut(SkillCategoryIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class InternshipIn(BaseModel):
    year: str = Field(min_length=1, max_length=16)
    role: str = Field(min_length=1, max_length=200)
    organization: str = Field(min_length=1, max_length=220)
    bullets: list[str] = Field(default_factory=list)
    sort_order: int = 0


class InternshipOut(InternshipIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CertificationIn(BaseModel):
    title: str = Field(min_length=1, max_length=220)
    issuer: str = Field(min_length=1, max_length=200)
    issued_date: str = Field(min_length=1, max_length=60)
    sort_order: int = 0


class CertificationOut(CertificationIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ContactMessageIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=180)
    subject: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1, max_length=4000)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip()
        if not EMAIL_RE.match(cleaned):
            raise ValueError("Please enter a valid email address.")
        return cleaned

    @field_validator("name", "subject", "message")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank.")
        return cleaned


class ContactMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    subject: str
    message: str
    is_read: bool
    created_at: datetime


class LoginRequest(BaseModel):
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_seconds: int


class ReadStatusUpdate(BaseModel):
    is_read: Optional[bool] = True
