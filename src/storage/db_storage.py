import json
import logging
from typing import List, Dict, Optional
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.storage.models import JobPostingDB
from src.schemas.job import JobPosting, JobType, JobLevel

logger = logging.getLogger(__name__)


class DBStorage:
    """Database storage abstraction - Optimized version"""
    
    # Type conversion maps for efficiency
    JOB_TYPE_MAP = {
        JobType.FULL_TIME: "full-time",
        JobType.PART_TIME: "part-time",
        JobType.CONTRACT: "contract",
        JobType.REMOTE: "remote",
        JobType.HYBRID: "hybrid",
    }
    
    def __init__(self, db: Optional[Session] = None):
        self.db = db
    
    def __enter__(self):
        if not self.db:
            self.db = next(get_db())
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.db:
            self.db.close()
    
    def _convert_job_type(self, job_type) -> str:
        """Convert job_type to database format string"""
        if isinstance(job_type, JobType):
            return self.JOB_TYPE_MAP.get(job_type, "full-time")
        elif isinstance(job_type, str):
            # Normalize string format
            job_type_lower = job_type.lower().replace('_', '-')
            valid_types = ["full-time", "part-time", "contract", "remote", "hybrid"]
            return job_type_lower if job_type_lower in valid_types else "full-time"
        
        return "full-time"
    
    def _convert_level(self, level) -> Optional[str]:
        """Convert level to database format string"""
        if not level:
            return None
        
        if isinstance(level, JobLevel):
            return level.value
        elif isinstance(level, str):
            return level.lower()
        
        return None
    
    def _serialize_list(self, data: List) -> str:
        """Serialize list to JSON string"""
        return json.dumps(data or [])
    
    def _job_posting_to_db(self, job_posting: JobPosting) -> Dict:
        """Convert JobPosting to database dict - centralized conversion"""
        return {
            "job_id": job_posting.job_id,
            "title": job_posting.title,
            "company_name": job_posting.company_name or "Unknown Company",
            "location": job_posting.location or "",
            "is_remote": job_posting.is_remote,
            "job_type": self._convert_job_type(job_posting.job_type),
            "level": self._convert_level(job_posting.level),
            "description": job_posting.description or "",
            "requirements_text": job_posting.requirements_text or "",
            "required_skills": self._serialize_list(job_posting.requirements.required_skills),
            "preferred_skills": self._serialize_list(job_posting.requirements.preferred_skills),
            "experience_years_min": job_posting.requirements.experience_years_min,
            "experience_years_max": job_posting.requirements.experience_years_max,
            "education_level": job_posting.requirements.education_level,
            "certifications": self._serialize_list(job_posting.requirements.certifications),
            "salary_min": job_posting.salary_min,
            "salary_max": job_posting.salary_max,
            "salary_currency": job_posting.salary_currency,
            "salary_text": job_posting.salary_text or "",
            "benefits": self._serialize_list(job_posting.benefits),
            "source": job_posting.source,
            "source_url": job_posting.source_url,
            "posted_date": job_posting.posted_date,
            "crawled_at": job_posting.crawled_at
        }
    
    def save_job(self, job_posting: JobPosting) -> Optional[JobPostingDB]:
        """Save job posting to database"""
        try:
            # Check if job already exists
            existing = self.db.query(JobPostingDB).filter(
                JobPostingDB.job_id == job_posting.job_id
            ).first()
            
            if existing:
                logger.info(f"Job {job_posting.job_id} already exists, updating...")
                return self._update_job_internal(existing, job_posting)
            
            # Create new job
            job_data = self._job_posting_to_db(job_posting)
            job_db = JobPostingDB(**job_data)
            
            self.db.add(job_db)
            self.db.commit()
            self.db.refresh(job_db)
            
            logger.info(f"✓ Job {job_posting.job_id} saved successfully")
            return job_db
            
        except Exception as e:
            logger.error(f"Error saving job {job_posting.job_id}: {e}")
            if self.db:
                self.db.rollback()
            return None
    
    def _update_job_internal(self, job_db: JobPostingDB, job_posting: JobPosting) -> Optional[JobPostingDB]:
        """Internal method to update existing job"""
        try:
            job_data = self._job_posting_to_db(job_posting)
            
            # Update all fields
            for key, value in job_data.items():
                if hasattr(job_db, key):
                    setattr(job_db, key, value)
            
            self.db.commit()
            self.db.refresh(job_db)
            
            logger.info(f"✓ Job {job_posting.job_id} updated successfully")
            return job_db
            
        except Exception as e:
            logger.error(f"Error updating job {job_posting.job_id}: {e}")
            if self.db:
                self.db.rollback()
            return None
    
    def update_job(self, job_id: str, job_posting: JobPosting) -> Optional[JobPostingDB]:
        """Update existing job by ID"""
        try:
            job = self.db.query(JobPostingDB).filter(JobPostingDB.job_id == job_id).first()
            if not job:
                logger.warning(f"Job {job_id} not found for update")
                return None
            
            return self._update_job_internal(job, job_posting)
            
        except Exception as e:
            logger.error(f"Error updating job {job_id}: {e}")
            if self.db:
                self.db.rollback()
            return None
    
    def get_job(self, job_id: str) -> Optional[JobPostingDB]:
        """Get job by ID"""
        try:
            return self.db.query(JobPostingDB).filter(
                JobPostingDB.job_id == job_id
            ).first()
        except Exception as e:
            logger.error(f"Error getting job {job_id}: {e}")
            return None
    
    def get_jobs(self, limit: int = 100, offset: int = 0) -> List[JobPostingDB]:
        """Get jobs with pagination"""
        try:
            return self.db.query(JobPostingDB).order_by(
                JobPostingDB.crawled_at.desc()
            ).offset(offset).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting jobs: {e}")
            return []
    
    def get_jobs_by_company(self, company_name: str, limit: int = 100) -> List[JobPostingDB]:
        """Get jobs by company name"""
        try:
            return self.db.query(JobPostingDB).filter(
                JobPostingDB.company_name.ilike(f"%{company_name}%")
            ).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting jobs by company: {e}")
            return []
    
    def delete_job(self, job_id: str) -> bool:
        """Delete job by ID"""
        try:
            job = self.get_job(job_id)
            if job:
                self.db.delete(job)
                self.db.commit()
                logger.info(f"✓ Job {job_id} deleted successfully")
                return True
            logger.warning(f"Job {job_id} not found for deletion")
            return False
        except Exception as e:
            logger.error(f"Error deleting job {job_id}: {e}")
            if self.db:
                self.db.rollback()
            return False
    
    def bulk_save_jobs(self, job_postings: List[JobPosting]) -> Dict[str, int]:
        """Bulk save multiple jobs - more efficient"""
        stats = {"saved": 0, "updated": 0, "failed": 0}
        
        for job_posting in job_postings:
            try:
                result = self.save_job(job_posting)
                if result:
                    # Check if it was an update
                    existing = self.db.query(JobPostingDB).filter(
                        JobPostingDB.job_id == job_posting.job_id
                    ).first()
                    if existing.id == result.id:
                        stats["updated"] += 1
                    else:
                        stats["saved"] += 1
                else:
                    stats["failed"] += 1
            except Exception as e:
                logger.error(f"Error in bulk save for job {job_posting.job_id}: {e}")
                stats["failed"] += 1
                continue
        
        return stats