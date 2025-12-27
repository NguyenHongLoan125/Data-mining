# src/storage/job_storage.py
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import logging
from sqlalchemy.orm import Session
from src.storage.models import JobPostingDB, JobLevelEnum, JobTypeEnum

logger = logging.getLogger(__name__)

class JobStorage:
    def __init__(self, db: Session):
        self.db = db
    
    def save_job(self, job_data: Dict) -> Optional[JobPostingDB]:
        """Lưu job vào database"""
        try:
            # Kiểm tra xem job đã tồn tại chưa
            job_id = job_data.get("job_id")
            if not job_id:
                logger.error("Job data missing job_id")
                return None
                
            existing = self.db.query(JobPostingDB).filter(
                JobPostingDB.job_id == job_id
            ).first()
            
            if existing:
                logger.info(f"Job {job_id} already exists, updating...")
                return self.update_job(existing.id, job_data)
            
            # Lấy requirements từ job_data
            requirements = job_data.get("requirements", {})
            if isinstance(requirements, dict):
                req_data = requirements
            else:
                req_data = requirements.dict() if hasattr(requirements, 'dict') else {}
            
            # Tạo job mới
            job_db = JobPostingDB(
                job_id=job_id,
                title=job_data.get("title", ""),
                company_name=job_data.get("company_name", ""),
                location=job_data.get("location"),
                is_remote=job_data.get("is_remote", False),
                job_type=JobTypeEnum(job_data.get("job_type", "full-time")),
                level=JobLevelEnum(job_data.get("level")) if job_data.get("level") else None,
                description=job_data.get("description", ""),
                requirements_text=job_data.get("requirements_text", ""),
                required_skills=req_data.get("required_skills", []),
                preferred_skills=req_data.get("preferred_skills", []),
                experience_years_min=req_data.get("experience_years_min"),
                experience_years_max=req_data.get("experience_years_max"),
                education_level=req_data.get("education_level"),
                certifications=req_data.get("certifications", []),
                salary_min=job_data.get("salary_min"),
                salary_max=job_data.get("salary_max"),
                salary_currency=job_data.get("salary_currency", "VND"),
                salary_text=job_data.get("salary_text"),
                benefits=job_data.get("benefits", []),
                source=job_data.get("source", "itviec"),
                source_url=job_data.get("source_url"),
                posted_date=job_data.get("posted_date"),
                crawled_at=job_data.get("crawled_at", datetime.utcnow())
            )
            
            self.db.add(job_db)
            self.db.commit()
            self.db.refresh(job_db)
            
            logger.info(f"Job {job_id} saved successfully")
            return job_db
            
        except Exception as e:
            logger.error(f"Error saving job {job_data.get('job_id')}: {e}")
            self.db.rollback()
            return None
    
    def update_job(self, job_id: int, job_data: Dict) -> Optional[JobPostingDB]:
        """Cập nhật job"""
        try:
            job = self.db.query(JobPostingDB).filter(JobPostingDB.id == job_id).first()
            if not job:
                return None
            
            # Cập nhật các trường
            for key, value in job_data.items():
                if hasattr(job, key) and key not in ["id", "job_id"]:
                    setattr(job, key, value)
            
            job.crawled_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(job)
            
            return job
        except Exception as e:
            logger.error(f"Error updating job {job_id}: {e}")
            self.db.rollback()
            return None
    
    def get_job_by_id(self, job_id: str) -> Optional[JobPostingDB]:
        """Lấy job theo job_id"""
        return self.db.query(JobPostingDB).filter(JobPostingDB.job_id == job_id).first()
    
    def get_jobs_by_company(self, company_name: str, limit: int = 100) -> List[JobPostingDB]:
        """Lấy jobs theo tên công ty"""
        return self.db.query(JobPostingDB).filter(
            JobPostingDB.company_name.ilike(f"%{company_name}%")
        ).limit(limit).all()
    
    def get_recent_jobs(self, limit: int = 50) -> List[JobPostingDB]:
        """Lấy jobs gần đây nhất"""
        return self.db.query(JobPostingDB).order_by(
            JobPostingDB.crawled_at.desc()
        ).limit(limit).all()
    
    def delete_job(self, job_id: str) -> bool:
        """Xóa job"""
        try:
            job = self.get_job_by_id(job_id)
            if job:
                self.db.delete(job)
                self.db.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting job {job_id}: {e}")
            self.db.rollback()
            return False


# Giữ lại JSONStorage nếu cần
class JSONStorage:
    """JSON storage for job data"""
    
    def __init__(self, base_dir: Optional[str] = None):
        from src.config.settings import crawler_settings
        self.base_dir = base_dir or crawler_settings.RAW_JOBS_DIR
    
    def save_job(self, job_data: Dict, filename: Optional[str] = None) -> str:
        """Save job data to JSON file"""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                job_id = job_data.get("job_id", "unknown")
                filename = f"job_{job_id}_{timestamp}.json"
            
            filepath = os.path.join(self.base_dir, filename)
            
            # Create directory if not exists
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(job_data, f, ensure_ascii=False, indent=2, default=str)
            
            logger.info(f"Job saved to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving JSON file: {e}")
            return ""
    
    def load_job(self, filepath: str) -> Optional[Dict]:
        """Load job data from JSON file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading JSON file {filepath}: {e}")
            return None
    
    def list_jobs(self) -> List[str]:
        """List all job JSON files"""
        try:
            return [
                os.path.join(self.base_dir, f)
                for f in os.listdir(self.base_dir)
                if f.endswith('.json')
            ]
        except Exception as e:
            logger.error(f"Error listing job files: {e}")
            return []