# src/schemas/match_result.py

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from datetime import datetime


# ===== ENUM =====
class MatchCategory(str, Enum):
    """
    Phân loại mức độ phù hợp.
    """

    POTENTIAL = "potential"
    REVIEW_NEEDED = "review_needed"
    NOT_SUITABLE = "not_suitable"


# ===== SCORE =====
class MatchScore(BaseModel):
    """
    Điểm matching chi tiết.
    """

    overall_score: float = Field(..., ge=0, le=100)
    category: MatchCategory

    skill_score: float = Field(..., ge=0, le=100)
    experience_score: float = Field(..., ge=0, le=100)
    text_similarity: float = Field(..., ge=0, le=1)


# ===== GAP ANALYSIS =====
class GapAnalysis(BaseModel):
    """
    Phân tích thiếu hụt giữa CV và JD.
    """

    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    extra_skills: List[str] = Field(default_factory=list)

    skill_match_ratio: float = Field(..., ge=0, le=1)

    required_experience_years: Optional[float] = None
    candidate_experience_years: float
    experience_gap: float

    recommendations: List[str] = Field(default_factory=list)


# ===== MATCH RESULT =====
class MatchResult(BaseModel):
    """
    Kết quả match của 1 CV với 1 Job.
    """

    cv_id: str
    job_id: str
    job_title: str
    company_name: str

    score: MatchScore
    gap_analysis: GapAnalysis

    matched_at: datetime = Field(default_factory=datetime.utcnow)
    rank: Optional[int] = None


# ===== FINAL OUTPUT =====
class CompanyRanking(BaseModel):
    """
    OUTPUT CHÍNH:
    Với 1 CV → danh sách job/company xếp hạng.
    """

    cv_id: str
    candidate_name: Optional[str] = None
    candidate_skills: List[str] = Field(default_factory=list)

    rankings: List[MatchResult]

    total_jobs_analyzed: int
    potential_count: int
    review_needed_count: int
    not_suitable_count: int

    top_companies: List[str] = Field(default_factory=list)
    common_skill_gaps: List[str] = Field(default_factory=list)

    generated_at: datetime = Field(default_factory=datetime.utcnow)
