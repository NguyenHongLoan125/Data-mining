import time
import re
import logging
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Optional, Generator, List
from selenium.webdriver.common.by import By

from src.crawlers.job_crawler import JobCrawler
from src.crawlers.selenium_mixin import SeleniumMixin
from src.schemas.job import JobPosting, JobRequirements, JobType, JobLevel

logger = logging.getLogger(__name__)


class ITViecCrawler(JobCrawler, SeleniumMixin):
    def _detect_job_type(self, page_content) -> JobType:
        """Detect job type from page content"""
        try:
            # Look for work mode indicators with SVG icons
            work_mode_elements = page_content.find_elements(
                By.XPATH, 
                '//span[@class="normal-text text-rich-grey" and contains(text(), "office") or contains(text(), "Hybrid") or contains(text(), "Remote")]'
            )
            
            for elem in work_mode_elements:
                text = elem.text.strip().lower()
                
                if "remote" in text or "work from home" in text:
                    return JobType.REMOTE
                elif "hybrid" in text:
                    return JobType.HYBRID
                elif "at office" in text or "office" in text:
                    return JobType.FULL_TIME
            
            # Check page source for keywords
            try:
                page_source = page_content.page_source.lower()
                
                if "part-time" in page_source or "bán thời gian" in page_source:
                    return JobType.PART_TIME
                elif "contract" in page_source or "hợp đồng" in page_source:
                    return JobType.CONTRACT
                elif "remote" in page_source or "làm từ xa" in page_source:
                    return JobType.REMOTE
                elif "hybrid" in page_source or "kết hợp" in page_source:
                    return JobType.HYBRID
            except:
                pass
            
        except Exception as e:
            logger.debug(f"Error detecting job type: {e}")
        
        # Default to FULL_TIME
        return JobType.FULL_TIME
    
    def _extract_location_and_metadata(self, page_content) -> Dict:
        """Extract location, job level, and job type from page"""
        metadata = {
            "location": "",
            "is_remote": False,
            "job_level": None,
            "job_type": JobType.FULL_TIME
        }
        
        try:
            # Find location using map-pin icon
            location_xpath = '//svg/use[contains(@href,"map-pin")]/ancestor::svg/following-sibling::span[@class="normal-text text-rich-grey"]'
            location_elem = page_content.find_element(By.XPATH, location_xpath)
            
            if location_elem:
                location_text = location_elem.text.strip()
                metadata["location"] = location_text
                
                # Check if remote
                location_lower = location_text.lower()
                metadata["is_remote"] = any(
                    word in location_lower
                    for word in ["remote", "từ xa", "work from home", "online"]
                )
                logger.info(f"✓ Found location: {location_text}")
        
        except Exception as e:
            logger.debug(f"Location extraction failed: {e}")
            
            # Fallback: find any span with location-like text
            try:
                location_spans = page_content.find_elements(
                    By.CSS_SELECTOR, 
                    'span.normal-text.text-rich-grey'
                )
                
                for span in location_spans:
                    text = span.text.strip()
                    # Check if it looks like a location (contains address keywords)
                    if any(word in text.lower() for word in ["ward", "district", "street", "phường", "quận", "đường", "ho chi minh", "hanoi"]):
                        if len(text) > 10 and len(text) < 200:
                            metadata["location"] = text
                            logger.info(f"✓ Found location (fallback): {text}")
                            break
            except:
                pass
        
        # Detect job type
        metadata["job_type"] = self._detect_job_type(page_content)
        
        # Detect job level from page
        try:
            # Check for "Fresher Accepted" link
            fresher_link = page_content.find_elements(
                By.CSS_SELECTOR, 
                'a[href*="fresher-accepted"], a[href*="Fresher+Accepted"]'
            )
            if fresher_link:
                metadata["job_level"] = JobLevel.FRESHER
                logger.info("✓ Found job level: Fresher (from link)")
        except:
            pass
        
        return metadata
    
    """ITViec crawler with Selenium - Optimized version"""
    
    BASE_URL = "https://itviec.com"
    JOBS_URL = "https://itviec.com/it-jobs"
    
    # Selectors - centralized for easy maintenance
    SELECTORS = {
        'job_title': 'h3[data-search--job-selection-target="jobTitle"]',
        'company_name': 'div.employer-name',
        'location_container': 'div.d-flex.flex-column.gap-2',
        'location_text': 'span.normal-text.text-rich-grey',
        'description_xpath': '//div[contains(@class,"paragraph")][.//h2[normalize-space()="Job description"]]',
        'requirements_xpath': '//div[contains(@class,"paragraph")][.//h2[normalize-space()="Your skills and experience"]]',
        'skills': 'a.itag, .skill-tag, .tag, .badge',
        'preferred_skills': 'div.d-flex.flex-wrap.igap-2 a.itag',
        'salary': 'span.ips-2.fw-500',
        "benefits_xpath": '//div[contains(@class,"paragraph")][.//h2[contains(text(),"Why you\'ll love working here")]]',
        'job_level_link': 'a[href*="fresher-accepted"]',
        'work_mode': 'svg[fill="none"] + span.normal-text.text-rich-grey',
    }
    
    def __init__(self, headless: bool = False, **kwargs):
        super().__init__(source="itviec", **kwargs)
        self.driver = self._init_driver(headless=headless)
    
    def _generate_job_id(self, url: str) -> str:
        """Generate job ID from URL"""
        if "/it-jobs/" in url:
            job_slug = url.split("/it-jobs/")[1].split("?")[0]
            return f"itviec_{job_slug}"
        url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
        return f"itviec_{url_hash}"
    
    def _detect_level(self, title: str, page_content=None) -> Optional[JobLevel]:
        """Detect job level from title and page content"""
        # First check page content for explicit level indicators
        if page_content:
            try:
                # Check for "Fresher Accepted" link
                fresher_links = page_content.find_elements(By.CSS_SELECTOR, 'a[href*="fresher-accepted"]')
                if fresher_links:
                    return JobLevel.FRESHER
            except:
                pass
        
        # Fall back to title detection
        if not title:
            return None
        
        title_lower = title.lower()
        level_map = {
            JobLevel.INTERN: ["intern", "thực tập"],
            JobLevel.FRESHER: ["fresher", "mới tốt nghiệp"],
            JobLevel.JUNIOR: ["junior", "jr"],
            JobLevel.SENIOR: ["senior", "sr"],
            JobLevel.LEAD: ["lead", "trưởng nhóm"],
            JobLevel.MANAGER: ["manager", "quản lý"],
            JobLevel.MIDDLE: ["mid", "middle"],
        }
        
        for level, keywords in level_map.items():
            if any(keyword in title_lower for keyword in keywords):
                return level
        
        return None
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL"""
        if url.startswith("/"):
            url = f"{self.BASE_URL}{url}"
        elif not url.startswith("http"):
            url = f"{self.BASE_URL}/{url}"
        
        # Remove query parameters
        if "?" in url:
            url = url.split("?")[0]
        
        return url
    
    def _extract_job_info_from_list(self, job_elem) -> Optional[Dict]:
        """Extract job info from list page element"""
        try:
            title = job_elem.text.strip()
            link = job_elem.get_attribute("data-url")
            
            if not title or not link:
                return None
            
            link = self._normalize_url(link)
            
            # Try to find company name on list page
            company_name = ""
            try:
                company_xpath = "./following::a[contains(@href, '/companies/') and contains(@class, 'text-rich-grey')][1]"
                company_link = job_elem.find_element(By.XPATH, company_xpath)
                if company_link:
                    company_name = company_link.text.strip()
            except:
                pass
            
            return {
                "title": title,
                "url": link,
                "company_name": company_name
            }
        except Exception as e:
            logger.warning(f"Error extracting job info: {e}")
            return None
    
    def _extract_experience_years(self, description: str) -> Dict[str, Optional[int]]:
        """Extract experience years from description"""
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of)?\s*experience',
            r'(\d+)\+?\s*năm\s*(?:kinh nghiệm)?',
            r'kinh nghiệm\s*(\d+)\+?\s*năm',
            r'(\d+)\s*-\s*(\d+)\s*năm\s*kinh nghiệm',
            r'(\d+)\s*-\s*(\d+)\s*years?\s*experience'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            if matches:
                try:
                    if len(matches[0]) == 2:
                        return {
                            "experience_years_min": int(matches[0][0]),
                            "experience_years_max": int(matches[0][1])
                        }
                    else:
                        years = [int(match) for match in matches if isinstance(match, str)]
                        if years:
                            return {"experience_years_min": min(years), "experience_years_max": None}
                except (ValueError, IndexError):
                    continue
        
        return {"experience_years_min": None, "experience_years_max": None}
    
    def _extract_salary(self, description: str) -> Dict:
        """Extract salary from description"""
        patterns = [
            r'lương[\s:]*([\d,\.\s\-—]+)\s*(triệu|tr|VND|USD|\$|k|triệu VND|triệu đồng)',
            r'salary[\s:]*([\d,\.\s\-—]+)\s*(million|VND|USD|\$)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            if matches:
                salary_range = matches[0][0].strip()
                unit = matches[0][1].strip()
                salary_text = f"{salary_range} {unit}"
                
                numbers = re.findall(r'[\d,\.]+', salary_range.replace(' ', ''))
                if numbers:
                    try:
                        nums = [float(num.replace(',', '')) for num in numbers]
                        return {
                            "salary_min": min(nums) if len(nums) >= 2 else nums[0],
                            "salary_max": max(nums) if len(nums) >= 2 else None,
                            "salary_text": salary_text
                        }
                    except:
                        pass
                
                return {"salary_min": None, "salary_max": None, "salary_text": salary_text}
        
        return {"salary_min": None, "salary_max": None, "salary_text": ""}
    
    def _parse_job_detail(self, url: str, title: str, company_from_list: str = "") -> Optional[Dict]:
        """Parse job detail page"""
        job_id = self._generate_job_id(url)
        
        job_data = {
            "job_id": job_id,
            "title": title,
            "company_name": company_from_list or "",
            "location": "",
            "is_remote": False,
            "job_type": JobType.FULL_TIME,
            "level": None,
            "description": "",
            "requirements_text": "",
            "required_skills": [],
            "preferred_skills": [],
            "experience_years_min": None,
            "experience_years_max": None,
            "education_level": None,
            "certifications": [],
            "salary_min": None,
            "salary_max": None,
            "salary_currency": "VND",
            "salary_text": "",
            "benefits": [],
            "posted_date": datetime.now(),
            "source_url": url,
            "source": self.source,
            "crawled_at": datetime.utcnow()
        }
        
        try:
            main_window = self.driver.current_window_handle
            
            if not self._open_new_tab(self.driver, url):
                return job_data
            
            # CRITICAL: Wait longer for Cloudflare to pass
            logger.info("⏳ Waiting for Cloudflare check to complete...")
            
            # Wait up to 45 seconds for Cloudflare to pass
            max_wait_time = 45
            start_time = time.time()
            cloudflare_passed = False
            
            while (time.time() - start_time) < max_wait_time:
                time.sleep(3)  # Check every 3 seconds
                
                if not self._check_cloudflare(self.driver):
                    cloudflare_passed = True
                    logger.info("✓ Cloudflare check passed!")
                    break
                else:
                    elapsed = int(time.time() - start_time)
                    logger.info(f"⏳ Still waiting for Cloudflare... ({elapsed}s/{max_wait_time}s)")
            
            if not cloudflare_passed:
                logger.error(f"❌ Cloudflare still blocking after {max_wait_time}s: {url}")
                self._close_current_tab(self.driver, main_window)
                return None
            
            # Extra wait for page to fully render
            logger.info("⏳ Waiting for page to fully render...")
            time.sleep(5)
            self._scroll_to_bottom(self.driver, delay=3)
            
            # Extract location, job type, and job level using new method
            metadata = self._extract_location_and_metadata(self.driver)
            job_data["location"] = metadata["location"]
            job_data["is_remote"] = metadata["is_remote"]
            job_data["job_type"] = metadata["job_type"]
            
            # Set job level (prioritize from page content, then title)
            if metadata["job_level"]:
                job_data["level"] = metadata["job_level"]
            else:
                job_data["level"] = self._detect_level(title, self.driver)
            
            # Extract company name (if not found on list page)
            if not job_data["company_name"]:
                company_elem = self._wait_for_element(
                    self.driver, By.CSS_SELECTOR, self.SELECTORS['company_name'], timeout=10
                )
                if company_elem:
                    job_data["company_name"] = company_elem.text.strip()
            
            # Extract description với nhiều fallback selectors
            # desc_elem = self._wait_for_element(
            #     self.driver, By.CSS_SELECTOR, self.SELECTORS['description'], timeout=10
            # )
            # ===== Extract Job Description =====
            try:
                desc_elem = self._wait_for_element(
                    self.driver,
                    By.XPATH,
                    self.SELECTORS['description_xpath'],
                    timeout=10
                )
                if desc_elem:
                    job_data["description"] = desc_elem.text.strip()[:15000]
            except Exception as e:
                logger.warning(f"Description not found: {e}")

            # ===== Extract Requirements =====
            try:
                req_elem = self._wait_for_element(
                    self.driver,
                    By.XPATH,
                    self.SELECTORS['requirements_xpath'],
                    timeout=10
                )
                if req_elem:
                    job_data["requirements_text"] = req_elem.text.strip()[:15000]
            except Exception as e:
                logger.warning(f"Requirements not found: {e}")

            # Lương min max vnđ usd
            try:
                salary_elem = self._wait_for_element(
                    self.driver,
                    By.CSS_SELECTOR,
                    self.SELECTORS['salary'],
                    timeout=5
                )

                if salary_elem:
                    salary_text = salary_elem.text.strip()  # "1,500 - 2,500 USD"
                    job_data["salary_text"] = salary_text

                    import re
                    numbers = re.findall(r'[\d,]+', salary_text)
                    currency_match = re.search(r'(USD|VND|EUR)', salary_text)

                    if numbers:
                        nums = [int(n.replace(',', '')) for n in numbers]
                        job_data["salary_min"] = nums[0]
                        job_data["salary_max"] = nums[1] if len(nums) > 1 else None

                    if currency_match:
                        job_data["salary_currency"] = currency_match.group(1)
            except Exception as e:
                logger.warning(f"Salary not found: {e}")


            # benefits
            try:
                ben_elem = self._wait_for_element(
                    self.driver,
                    By.XPATH,
                    self.SELECTORS['benefits_xpath'],
                    timeout=10
                )
                if ben_elem:
                    benefits_text = ben_elem.text.strip()
                    job_data["benefits"] = [benefits_text]
            except Exception as e:
                logger.warning(f"Benefits not found: {e}")

            # Extract skills
            skill_elems = self.driver.find_elements(By.CSS_SELECTOR, self.SELECTORS['skills'])
            skills = []
            for elem in skill_elems:
                skill_text = elem.text.strip()
                if skill_text and 1 < len(skill_text) < 50:
                    if skill_text.lower() not in ['apply now', 'apply', 'view more', '...', 'read more']:
                        skills.append(skill_text)
            
            if skills:
                job_data["required_skills"] = list(dict.fromkeys(skills))
            try:
                preferred_skill_elems = self.driver.find_elements(
                    By.CSS_SELECTOR,
                    'div.d-flex.flex-wrap.igap-2 a.itag'
                )
                preferred_skills = [
                    e.text.strip()
                    for e in preferred_skill_elems
                    if e.text.strip()
                ]
                job_data["preferred_skills"] = list(dict.fromkeys(preferred_skills))
                logger.info(f"✓ Preferred skills: {job_data['preferred_skills']}")
            except Exception as e:
                logger.warning(f"Preferred skills not found: {e}")

            # Extract additional info from description
            if job_data["description"]:
                exp_data = self._extract_experience_years(job_data["description"])
                job_data.update(exp_data)
                
                salary_data = self._extract_salary(job_data["description"])
                job_data.update(salary_data)
            
            self._close_current_tab(self.driver, main_window)
            
            logger.info(f"✓ Successfully parsed: {title[:50]}...")
            logger.info(f"  Company: {job_data['company_name'] or 'Not found'}")
            logger.info(f"  Location: {job_data['location'] or 'Not found'}")
            logger.info(f"  Job Type: {job_data['job_type'].value}")
            logger.info(f"  Level: {job_data['level'].value if job_data['level'] else 'Not found'}")
            logger.info(f"  Description length: {len(job_data['description'])} chars")
            
            return job_data
            
        except Exception as e:
            logger.error(f"Error parsing job detail {url}: {e}")
            import traceback
            traceback.print_exc()
            try:
                self.driver.switch_to.window(main_window)
            except:
                pass
            return job_data
    
    def crawl(self, pages: int = 1, max_jobs: int = 5) -> Generator[JobPosting, None, None]:
        """Crawl jobs from ITViec and yield JobPosting objects"""
        try:
            for page in range(1, pages + 1):
                url = f"{self.JOBS_URL}?page={page}"
                logger.info(f"Loading page {page}: {url}")
                
                self.driver.get(url)
                time.sleep(5)
                
                self._scroll_to_bottom(self.driver, delay=3)
                
                # Find job elements
                job_elements = self.driver.find_elements(
                    By.CSS_SELECTOR, self.SELECTORS['job_title']
                )
                logger.info(f"Found {len(job_elements)} jobs on page {page}")
                
                job_infos = []
                for job_elem in job_elements[:max_jobs]:
                    job_info = self._extract_job_info_from_list(job_elem)
                    if job_info:
                        job_infos.append(job_info)
                
                # Process each job
                for idx, job_info in enumerate(job_infos, start=1):
                    try:
                        logger.info(f"[{idx}/{len(job_infos)}] Processing: {job_info['title'][:50]}...")
                        
                        job_data = self._parse_job_detail(
                            job_info['url'],
                            job_info['title'],
                            job_info.get('company_name', '')
                        )
                        
                        if job_data:
                            # Create JobPosting object
                            requirements = JobRequirements(
                                required_skills=job_data.get("required_skills", []),
                                preferred_skills=job_data.get("preferred_skills", []),
                                experience_years_min=job_data.get("experience_years_min"),
                                experience_years_max=job_data.get("experience_years_max"),
                                education_level=job_data.get("education_level"),
                                certifications=job_data.get("certifications", [])
                            )
                            
                            job_posting = JobPosting(
                                job_id=job_data["job_id"],
                                title=job_data["title"],
                                company_name=job_data["company_name"] or "Unknown Company",
                                location=job_data.get("location", ""),
                                is_remote=job_data.get("is_remote", False),
                                job_type=job_data.get("job_type", JobType.FULL_TIME),
                                level=job_data.get("level"),
                                description=job_data["description"] or "",
                                requirements_text=job_data.get("requirements_text", ""),
                                requirements=requirements,
                                salary_min=job_data.get("salary_min"),
                                salary_max=job_data.get("salary_max"),
                                salary_currency=job_data.get("salary_currency", "VND"),
                                salary_text=job_data.get("salary_text", ""),
                                benefits=job_data.get("benefits", []),
                                source=self.source,
                                source_url=job_data["source_url"],
                                posted_date=job_data.get("posted_date"),
                                crawled_at=job_data.get("crawled_at", datetime.utcnow())
                            )
                            
                            yield job_posting
                        
                        if idx < len(job_infos):
                            self.random_delay()
                            time.sleep(2)
                            
                    except Exception as e:
                        logger.error(f"Error processing job {idx}: {e}")
                        continue
            
        except Exception as e:
            logger.error(f"Error in crawl: {e}")
            raise
    
    def parse_item(self, raw_data) -> Dict:
        """Parse raw data for compatibility"""
        return raw_data
    
    def close(self):
        """Close driver"""
        self.close_driver()
    
    def __del__(self):
        """Destructor"""
        self.close()


if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    
    crawler = ITViecCrawler(delay_min=2, delay_max=4)
    
    try:
        count = 0
        for job_posting in crawler.crawl(pages=1, max_jobs=2):
            count += 1
            print(f"\n[{count}] JOB POSTING:")
            print(f"  Title: {job_posting.title[:50]}...")
            print(f"  Company: {job_posting.company_name}")
            print(f"  Location: {job_posting.location}")
            print(f"  Job Type: {job_posting.job_type}")
            print(f"  Level: {job_posting.level}")
            print(f"  Job ID: {job_posting.job_id}")
            
            if count >= 2:
                break
                
    finally:
        crawler.close()