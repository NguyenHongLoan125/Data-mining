# # src/storage/models.py
# from sqlalchemy import Column, String, Text, Integer, Float, Boolean, DateTime, JSON, Enum
# from sqlalchemy.dialects.mysql import JSON as MySQLJSON
# from sqlalchemy.ext.declarative import declarative_base
# from datetime import datetime
# import enum

# Base = declarative_base()

# class JobLevelEnum(str, enum.Enum):
#     INTERN = "intern"
#     FRESHER = "fresher"
#     JUNIOR = "junior"
#     MIDDLE = "middle"
#     SENIOR = "senior"
#     LEAD = "lead"
#     MANAGER = "manager"

# class JobTypeEnum(str, enum.Enum):
#     FULL_TIME = "full-time"
#     PART_TIME = "part-time"
#     CONTRACT = "contract"
#     REMOTE = "remote"
#     HYBRID = "hybrid"

# class JobPostingDB(Base):
#     __tablename__ = "job_postings"
    
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     job_id = Column(String(100), unique=True, nullable=False, index=True)
    
#     # Basic info
#     title = Column(String(500), nullable=False)
#     company_name = Column(String(200), nullable=False)
    
#     # Location
#     location = Column(String(200))
#     is_remote = Column(Boolean, default=False)
    
#     # Job type
#     job_type = Column(Enum(JobTypeEnum), nullable=False)
#     level = Column(Enum(JobLevelEnum))
    
#     # Content
#     description = Column(Text, nullable=False)
#     requirements_text = Column(Text)
    
#     # Requirements (stored as JSON)
#     required_skills = Column(MySQLJSON, default=list)
#     preferred_skills = Column(MySQLJSON, default=list)
#     experience_years_min = Column(Integer)
#     experience_years_max = Column(Integer)
#     education_level = Column(String(100))
#     certifications = Column(MySQLJSON, default=list)
    
#     # Salary
#     salary_min = Column(Float)
#     salary_max = Column(Float)
#     salary_currency = Column(String(10), default="VND")
#     salary_text = Column(String(200))
    
#     # Benefits
#     benefits = Column(MySQLJSON, default=list)
    
#     # Metadata
#     source = Column(String(50), nullable=False)
#     source_url = Column(String(500))
#     posted_date = Column(DateTime)
#     crawled_at = Column(DateTime, default=datetime.utcnow)
    
#     # Computed
#     text_vector = Column(JSON)  # Lưu dưới dạng JSON cho đơn giản
    
#     def to_dict(self):
#         """Chuyển thành dictionary"""
#         return {
#             "job_id": self.job_id,
#             "title": self.title,
#             "company_name": self.company_name,
#             "location": self.location,
#             "is_remote": self.is_remote,
#             "job_type": self.job_type.value,
#             "level": self.level.value if self.level else None,
#             "description": self.description,
#             "requirements_text": self.requirements_text,
#             "required_skills": self.required_skills,
#             "preferred_skills": self.preferred_skills,
#             "experience_years_min": self.experience_years_min,
#             "experience_years_max": self.experience_years_max,
#             "education_level": self.education_level,
#             "certifications": self.certifications,
#             "salary_min": self.salary_min,
#             "salary_max": self.salary_max,
#             "salary_currency": self.salary_currency,
#             "salary_text": self.salary_text,
#             "benefits": self.benefits,
#             "source": self.source,
#             "source_url": self.source_url,
#             "posted_date": self.posted_date,
#             "crawled_at": self.crawled_at
#         }



import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, Float, DateTime, Enum, JSON, Index
from sqlalchemy.ext.declarative import declarative_base
import enum

Base = declarative_base()

# Define enums that match the database
class JobTypeEnum(str, enum.Enum):
    FULL_TIME = "full-time"
    PART_TIME = "part-time"
    CONTRACT = "contract"
    REMOTE = "remote"
    HYBRID = "hybrid"

class JobLevelEnum(str, enum.Enum):
    INTERN = "intern"
    FRESHER = "fresher"
    JUNIOR = "junior"
    MIDDLE = "middle"
    SENIOR = "senior"
    LEAD = "lead"
    MANAGER = "manager"

class JobPostingDB(Base):
    __tablename__ = "job_postings"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(500), nullable=False)
    company_name = Column(String(200), nullable=False, index=True)
    location = Column(String(200))
    is_remote = Column(Boolean, default=False)
    
    # SỬA Ở ĐÂY: Sử dụng String thay vì Enum để tránh conflict
    job_type = Column(String(50), nullable=False, index=True)  # Thay Enum bằng String
    level = Column(String(50), index=True)  # Thay Enum bằng String
    
    description = Column(Text, nullable=False)
    requirements_text = Column(Text)
    required_skills = Column(JSON)
    preferred_skills = Column(JSON)
    experience_years_min = Column(Integer)
    experience_years_max = Column(Integer)
    education_level = Column(String(100))
    certifications = Column(JSON)
    salary_min = Column(Float)
    salary_max = Column(Float)
    salary_currency = Column(String(10), default="VND")
    salary_text = Column(String(200))
    benefits = Column(JSON)
    source = Column(String(50), nullable=False)
    source_url = Column(String(500))
    posted_date = Column(DateTime)
    crawled_at = Column(DateTime, default=lambda: datetime.utcnow())
    text_vector = Column(JSON)
    
    # Indexes
    __table_args__ = (
        Index('idx_job_id', 'job_id'),
        Index('idx_company', 'company_name'),
        Index('idx_crawled_at', 'crawled_at'),
        Index('idx_location', 'location'),
        Index('idx_job_type', 'job_type'),
        Index('idx_level', 'level'),
    )
