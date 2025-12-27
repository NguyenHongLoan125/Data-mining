# src/schemas/cv.py

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from datetime import datetime


# ===== ENUM =====
class EducationLevel(str, Enum):
    """
    Trình độ học vấn cao nhất.
    """
    HIGH_SCHOOL = "high_school"
    ASSOCIATE = "associate"
    BACHELOR = "bachelor"
    MASTER = "master"
    PHD = "phd"
    OTHER = "other"


# ===== STAGE 1 =====
class CVData(BaseModel):
    """
    Stage 1: dữ liệu CV thô sau khi đọc PDF/DOCX.
    CHƯA xử lý NLP.
    """

    cv_id: str
    filename: str
    file_type: str  # pdf / docx
    raw_text: str
    parsed_at: datetime = Field(default_factory=datetime.utcnow)


# ===== SUB SCHEMAS =====
class Experience(BaseModel):
    """
    Một mục kinh nghiệm làm việc.
    """

    company: Optional[str] = None
    position: Optional[str] = None

    start_year: Optional[int] = None
    end_year: Optional[int] = None
    is_current: bool = False

    description: Optional[str] = None
    skills_used: List[str] = Field(default_factory=list)


class Education(BaseModel):
    """
    Một mục học vấn.
    """

    institution: Optional[str] = None
    degree: Optional[str] = None
    level: EducationLevel

    field_of_study: Optional[str] = None
    start_year: Optional[int] = None
    end_year: Optional[int] = None
    gpa: Optional[float] = None


# ===== STAGE 2 =====
class ExtractedCV(BaseModel):
    """
    Stage 2: CV đã được NLP parse thành structured data.
    """

    cv_id: str

    # === PERSONAL INFO ===
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None

    # === SUMMARY ===
    summary: Optional[str] = None

    # === SKILLS ===
    technical_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    all_skills: List[str] = Field(default_factory=list)

    # === EXPERIENCE ===
    experiences: List[Experience] = Field(default_factory=list)
    total_experience_years: float = 0.0

    # === EDUCATION ===
    education: List[Education] = Field(default_factory=list)
    highest_education: EducationLevel

    # === RAW DATA ===
    raw_text: str

    # === COMPUTED ===
    text_vector: Optional[List[float]] = None
    extracted_at: datetime = Field(default_factory=datetime.utcnow)

    def get_all_skills(self) -> List[str]:
        """
        Gộp technical + soft skills, loại trùng.
        """
        
        return list(set(self.technical_skills + self.soft_skills))

    def get_searchable_text(self) -> str:
        """
        Text dùng cho tìm kiếm và vector hóa.
        """
        
        return " ".join(
            filter(
                None,
                [
                    self.summary,
                    self.raw_text,
                    " ".join(self.technical_skills),
                    " ".join(self.soft_skills),
                ],
            )
        )
