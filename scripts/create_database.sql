-- scripts/create_database.sql
CREATE DATABASE IF NOT EXISTS job_crawler_db;
USE job_crawler_db;

CREATE TABLE IF NOT EXISTS job_postings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_id VARCHAR(100) UNIQUE NOT NULL,
    title VARCHAR(500) NOT NULL,
    company_name VARCHAR(200) NOT NULL,
    location VARCHAR(200),
    is_remote BOOLEAN DEFAULT FALSE,
    job_type ENUM('full-time', 'part-time', 'contract', 'remote', 'hybrid') NOT NULL,
    level ENUM('intern', 'fresher', 'junior', 'middle', 'senior', 'lead', 'manager'),
    description TEXT NOT NULL,
    requirements_text TEXT,
    required_skills JSON,
    preferred_skills JSON,
    experience_years_min INT,
    experience_years_max INT,
    education_level VARCHAR(100),
    certifications JSON,
    salary_min FLOAT,
    salary_max FLOAT,
    salary_currency VARCHAR(10) DEFAULT 'VND',
    salary_text VARCHAR(200),
    benefits JSON,
    source VARCHAR(50) NOT NULL,
    source_url VARCHAR(500),
    posted_date DATETIME,
    crawled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    text_vector JSON,
    INDEX idx_job_id (job_id),
    INDEX idx_company (company_name),
    INDEX idx_crawled_at (crawled_at),
    INDEX idx_location (location),
    INDEX idx_job_type (job_type),
    INDEX idx_level (level)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;