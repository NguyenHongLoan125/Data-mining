from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from datetime import datetime


# ===== ENUMS =====
class JobLevel(str, Enum):
    """
    Cấp độ công việc.
    Dùng Enum để tránh sai chính tả và thống nhất dữ liệu.
    """
    INTERN = "intern"
    FRESHER = "fresher"
    JUNIOR = "junior"
    MIDDLE = "middle"
    SENIOR = "senior"
    LEAD = "lead"
    MANAGER = "manager"


class JobType(str, Enum):
    """
    Loại hình công việc.
    """
    FULL_TIME = "full-time"
    PART_TIME = "part-time"
    CONTRACT = "contract"
    REMOTE = "remote"
    HYBRID = "hybrid"


# ===== SUB SCHEMA =====
class JobRequirements(BaseModel):
    """Yêu cầu công việc đã được trích xuất từ JD."""

    # Kỹ năng bắt buộc
    required_skills: List[str] = Field(default_factory=list)
    # Kỹ năng ưu tiên (nice-to-have)
    preferred_skills: List[str] = Field(default_factory=list)

    # Số năm kinh nghiệm yêu cầu
    experience_years_min: Optional[int] = None
    experience_years_max: Optional[int] = None

    # Trình độ học vấn
    education_level: Optional[str] = None
    # Chứng chỉ (AWS, Azure, ...)
    certifications: List[str] = Field(default_factory=list)


# ===== MAIN SCHEMA =====
class JobPosting(BaseModel):
    """Schema for Job Posting (JD)"""

    # === IDENTIFICATION ===
    job_id: str     # ID duy nhất (vd: itviec_abc123)

    # === BASIC INFO ===
    title: str
    company_name: str

    # === LOCATION ===
    location: Optional[str] = None
    is_remote: bool = False

    # === JOB TYPE ===
    job_type: JobType
    level: Optional[JobLevel] = None

    # === CONTENT ===
    description: str                   # JD đầy đủ                         
    requirements_text: str             # Text yêu cầu (raw)                         

    # === EXTRACTED REQUIREMENTS ===
    requirements: JobRequirements

    # === SALARY ===
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "VND"
    salary_text: Optional[str] = None        # text gốc (Up to $3000)

    # === BENEFITS ===
    benefits: List[str] = Field(default_factory=list)

    # === METADATA ===
    source: str                       # itviec / topdev / linkedin
    source_url: Optional[str] = None
    posted_date: Optional[datetime] = None
    crawled_at: datetime = Field(default_factory=datetime.utcnow)

    # === COMPUTED ===
    text_vector: Optional[List[float]] = None           # vector TF-IDF

    def get_full_text(self) -> str:
        """Gộp toàn bộ text để dùng cho vector hóa / search."""
        return " ".join(
            filter(
                None,
                [
                    self.title,
                    self.company_name,
                    self.description,
                    self.requirements_text,
                ],
            )
        )
