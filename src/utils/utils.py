"""
Common utility functions for the crawler project
"""

import re
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from urllib.parse import urlparse


class URLUtils:
    """URL manipulation utilities"""
    
    @staticmethod
    def normalize_url(url: str, base_url: str = "") -> str:
        """Normalize URL - add base, remove query params"""
        if not url:
            return ""
        
        # Add base URL if needed
        if url.startswith("/"):
            url = f"{base_url}{url}"
        elif not url.startswith("http") and base_url:
            url = f"{base_url}/{url}"
        
        # Remove query parameters
        if "?" in url:
            url = url.split("?")[0]
        
        return url
    
    @staticmethod
    def extract_domain(url: str) -> str:
        """Extract domain from URL"""
        try:
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return ""
    
    @staticmethod
    def generate_id_from_url(url: str, prefix: str = "") -> str:
        """Generate ID from URL using hash"""
        url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
        return f"{prefix}_{url_hash}" if prefix else url_hash


class TextUtils:
    """Text processing utilities"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters
        text = re.sub(r'[^\w\s\.,;:!?-]', '', text)
        return text.strip()
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 1000) -> str:
        """Truncate text to max length"""
        if not text or len(text) <= max_length:
            return text
        return text[:max_length] + "..."
    
    @staticmethod
    def extract_numbers(text: str) -> List[float]:
        """Extract all numbers from text"""
        numbers = re.findall(r'[\d,\.]+', text.replace(' ', ''))
        try:
            return [float(num.replace(',', '')) for num in numbers]
        except:
            return []


class DateUtils:
    """Date manipulation utilities"""
    
    @staticmethod
    def parse_relative_date(text: str) -> Optional[datetime]:
        """Parse relative date strings like '3 days ago'"""
        if not text:
            return None
        
        patterns = [
            (r'(\d+)\s*days?\s*ago', 'days'),
            (r'(\d+)\s*hours?\s*ago', 'hours'),
            (r'(\d+)\s*weeks?\s*ago', 'weeks'),
            (r'(\d+)\s*months?\s*ago', 'months'),
            (r'(\d+)\s*ngày\s*trước', 'days'),
            (r'(\d+)\s*giờ\s*trước', 'hours'),
            (r'(\d+)\s*tuần\s*trước', 'weeks'),
            (r'(\d+)\s*tháng\s*trước', 'months'),
        ]
        
        for pattern, unit in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = int(match.group(1))
                
                if unit == 'days':
                    return datetime.now() - timedelta(days=value)
                elif unit == 'hours':
                    return datetime.now() - timedelta(hours=value)
                elif unit == 'weeks':
                    return datetime.now() - timedelta(weeks=value)
                elif unit == 'months':
                    return datetime.now() - timedelta(days=value * 30)
        
        return None


class DataValidator:
    """Data validation utilities"""
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Validate email format"""
        if not email:
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        """Validate phone number format"""
        if not phone:
            return False
        # Remove common separators
        phone = re.sub(r'[\s\-\(\)\.]', '', phone)
        # Check if contains only digits and has reasonable length
        return phone.isdigit() and 8 <= len(phone) <= 15
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Validate URL format"""
        if not url:
            return False
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False


class ListUtils:
    """List manipulation utilities"""
    
    @staticmethod
    def deduplicate(items: List) -> List:
        """Remove duplicates while preserving order"""
        seen = set()
        result = []
        for item in items:
            # Handle unhashable types
            try:
                if item not in seen:
                    seen.add(item)
                    result.append(item)
            except TypeError:
                # For unhashable types, just check if in result
                if item not in result:
                    result.append(item)
        return result
    
    @staticmethod
    def flatten(nested_list: List[List]) -> List:
        """Flatten nested list"""
        return [item for sublist in nested_list for item in sublist]
    
    @staticmethod
    def chunk(items: List, chunk_size: int) -> List[List]:
        """Split list into chunks"""
        return [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]


class SalaryParser:
    """Salary parsing utilities"""
    
    @staticmethod
    def parse_salary_range(text: str) -> Dict[str, Optional[float]]:
        """Parse salary range from text"""
        if not text:
            return {"min": None, "max": None, "text": ""}
        
        patterns = [
            r'lương[\s:]*([\d,\.\s\-—]+)\s*(triệu|tr|VND|USD|\$|k)',
            r'salary[\s:]*([\d,\.\s\-—]+)\s*(million|VND|USD|\$|k)',
            r'([\d,\.\s\-—]+)\s*(triệu|tr|VND|USD|\$|k)\s*lương',
            r'\$\s*([\d,\.]+)\s*-\s*\$\s*([\d,\.]+)',
            r'([\d,\.]+)\s*-\s*([\d,\.]+)\s*(USD|VND|triệu)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                salary_range = matches[0][0].strip()
                numbers = TextUtils.extract_numbers(salary_range)
                
                if len(numbers) >= 2:
                    return {
                        "min": min(numbers),
                        "max": max(numbers),
                        "text": text
                    }
                elif len(numbers) == 1:
                    return {
                        "min": numbers[0],
                        "max": None,
                        "text": text
                    }
        
        return {"min": None, "max": None, "text": text}


class ExperienceParser:
    """Experience parsing utilities"""
    
    @staticmethod
    def parse_experience_years(text: str) -> Dict[str, Optional[int]]:
        """Parse experience years from text"""
        if not text:
            return {"min": None, "max": None}
        
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of)?\s*experience',
            r'(\d+)\+?\s*năm\s*(?:kinh nghiệm)?',
            r'kinh nghiệm\s*(\d+)\+?\s*năm',
            r'(\d+)\s*-\s*(\d+)\s*năm\s*kinh nghiệm',
            r'(\d+)\s*-\s*(\d+)\s*years?\s*experience',
            r'experience:\s*(\d+)\+?\s*years?',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    if len(matches[0]) == 2:
                        return {
                            "min": int(matches[0][0]),
                            "max": int(matches[0][1])
                        }
                    else:
                        years = [int(match) for match in matches if isinstance(match, str) and match.isdigit()]
                        if years:
                            return {"min": min(years), "max": None}
                except (ValueError, IndexError):
                    continue
        
        return {"min": None, "max": None}


# Convenience function to access all utilities
def get_utils():
    """Get all utility classes"""
    return {
        'url': URLUtils,
        'text': TextUtils,
        'date': DateUtils,
        'validator': DataValidator,
        'list': ListUtils,
        'salary': SalaryParser,
        'experience': ExperienceParser,
    }