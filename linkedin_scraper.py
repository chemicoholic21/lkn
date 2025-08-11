"""
LinkedIn Job Scraper for GCC Companies in Bengaluru
"""
import requests
from bs4 import BeautifulSoup
import json
import re
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
from urllib.parse import urlencode, quote_plus
import random
from company_verifier import CompanyVerifier
from config import TECH_ROLES, BENGALURU_GEO_ID, USER_AGENTS

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LinkedInJobScraper:
    def __init__(self, max_job_age_minutes: int = 30):
        self.max_job_age_minutes = max_job_age_minutes
        self.session = requests.Session()
        self.company_verifier = CompanyVerifier()
        self.setup_session()
        
    def setup_session(self):
        """Setup session with proper headers"""
        self.session.headers.update({
            'User-Agent': random.choice(USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def build_search_url(self, keywords: str, page: int = 0) -> str:
        """Build LinkedIn job search URL"""
        params = {
            'keywords': keywords,
            'location': 'Bengaluru, Karnataka, India',
            'geoId': BENGALURU_GEO_ID,
            'f_TPR': 'r86400',  # Last 24 hours
            'sortBy': 'DD',     # Sort by date (newest first)
            'start': page * 25
        }
        
        base_url = "https://www.linkedin.com/jobs/search"
        return f"{base_url}?{urlencode(params)}"
    
    def scrape_job_listings(self, keywords: str, max_pages: int = 5) -> List[Dict]:
        """Scrape job listings from LinkedIn"""
        all_jobs = []
        
        for page in range(max_pages):
            try:
                url = self.build_search_url(keywords, page)
                logger.info(f"Scraping page {page + 1} for keywords: {keywords}")
                
                # Add random delay to avoid rate limiting
                time.sleep(random.uniform(2, 5))
                
                response = self.session.get(url, timeout=15)
                response.raise_for_status()
                
                jobs = self.parse_job_listings(response.content, url)
                if not jobs:
                    logger.info(f"No jobs found on page {page + 1}, stopping")
                    break
                
                # Filter jobs by age
                recent_jobs = [job for job in jobs if self.is_job_recent(job)]
                all_jobs.extend(recent_jobs)
                
                logger.info(f"Found {len(recent_jobs)} recent jobs on page {page + 1}")
                
            except Exception as e:
                logger.error(f"Error scraping page {page + 1}: {e}")
                continue
        
        return all_jobs
    
    def parse_job_listings(self, html_content: bytes, source_url: str) -> List[Dict]:
        """Parse job listings from HTML content"""
        soup = BeautifulSoup(html_content, 'html.parser')
        jobs = []
        
        # LinkedIn job cards have specific selectors
        job_cards = soup.find_all('div', {'class': re.compile(r'base-card.*job.*')}) or \
                   soup.find_all('div', {'data-entity-urn': re.compile(r'.*job.*')}) or \
                   soup.find_all('li', {'class': re.compile(r'result-card.*job.*')})
        
        for card in job_cards:
            try:
                job = self.extract_job_details(card)
                if job:
                    jobs.append(job)
            except Exception as e:
                logger.warning(f"Error parsing job card: {e}")
                continue
        
        # Fallback: Try alternative parsing methods
        if not jobs:
            jobs = self.alternative_job_parsing(soup)
        
        return jobs
    
    def extract_job_details(self, job_card) -> Optional[Dict]:
        """Extract job details from a job card element"""
        try:
            # Extract job title
            title_elem = job_card.find('h3') or job_card.find('a', {'class': re.compile(r'.*job.*title.*')})
            title = title_elem.get_text(strip=True) if title_elem else "N/A"
            
            # Extract company name
            company_elem = job_card.find('h4') or job_card.find('a', {'class': re.compile(r'.*company.*')})
            company = company_elem.get_text(strip=True) if company_elem else "N/A"
            
            # Extract job link
            link_elem = job_card.find('a', href=True)
            job_link = link_elem['href'] if link_elem else "N/A"
            if job_link.startswith('/'):
                job_link = f"https://www.linkedin.com{job_link}"
            
            # Extract location (should be Bengaluru)
            location_elem = job_card.find('span', {'class': re.compile(r'.*location.*')})
            location = location_elem.get_text(strip=True) if location_elem else "N/A"
            
            # Extract posted time
            time_elem = job_card.find('time') or job_card.find('span', {'class': re.compile(r'.*time.*')})
            posted_time = time_elem.get_text(strip=True) if time_elem else "N/A"
            
            # Basic validation
            if title == "N/A" or company == "N/A":
                return None
            
            return {
                'title': title,
                'company': company,
                'location': location,
                'posted_time': posted_time,
                'job_link': job_link,
                'scraped_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.warning(f"Error extracting job details: {e}")
            return None
    
    def alternative_job_parsing(self, soup) -> List[Dict]:
        """Alternative parsing method for different LinkedIn layouts"""
        jobs = []
        
        # Try to find job data in script tags (LinkedIn often embeds JSON data)
        script_tags = soup.find_all('script', {'type': 'application/ld+json'})
        for script in script_tags:
            try:
                data = json.loads(script.string)
                if isinstance(data, dict) and 'jobPosting' in data.get('@type', '').lower():
                    job = self.parse_json_job_data(data)
                    if job:
                        jobs.append(job)
            except:
                continue
        
        return jobs
    
    def parse_json_job_data(self, data: Dict) -> Optional[Dict]:
        """Parse job data from JSON-LD format"""
        try:
            return {
                'title': data.get('title', 'N/A'),
                'company': data.get('hiringOrganization', {}).get('name', 'N/A'),
                'location': data.get('jobLocation', {}).get('address', {}).get('addressLocality', 'N/A'),
                'posted_time': data.get('datePosted', 'N/A'),
                'job_link': data.get('url', 'N/A'),
                'description': data.get('description', '')[:200] + '...',
                'scraped_at': datetime.now().isoformat()
            }
        except:
            return None
    
    def is_job_recent(self, job: Dict) -> bool:
        """Check if job was posted within the specified time window"""
        posted_time = job.get('posted_time', '')
        
        if not posted_time:
            return False
        
        try:
            # Parse different time formats
            if 'minute' in posted_time.lower():
                match = re.search(r'(\d+)', posted_time)
                if match:
                    minutes = int(match.group(1))
                    return minutes <= self.max_job_age_minutes
            elif 'hour' in posted_time.lower():
                match = re.search(r'(\d+)', posted_time)
                if match:
                    hours = int(match.group(1))
                    return hours * 60 <= self.max_job_age_minutes
            elif 'day' in posted_time.lower():
                match = re.search(r'(\d+)', posted_time)
                if match:
                    days = int(match.group(1))
                    return days * 24 * 60 <= self.max_job_age_minutes
            
            # If we can't parse, assume it's recent for now
            return True
            
        except:
            return True
    
    def get_job_details(self, job_url: str) -> Dict:
        """Get detailed job information from job URL"""
        try:
            time.sleep(random.uniform(1, 3))
            response = self.session.get(job_url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract job description
            desc_elem = soup.find('div', {'class': re.compile(r'.*description.*')})
            description = desc_elem.get_text(strip=True)[:300] + '...' if desc_elem else "N/A"
            
            # Extract skills
            skills = self.extract_skills_from_description(description)
            
            # Extract experience requirements
            experience = self.extract_experience_from_description(description)
            
            # Extract salary if available
            salary = self.extract_salary_from_description(description)
            
            return {
                'description': description,
                'skills': skills,
                'experience': experience,
                'salary': salary
            }
            
        except Exception as e:
            logger.warning(f"Error getting job details from {job_url}: {e}")
            return {
                'description': "N/A",
                'skills': "N/A", 
                'experience': "N/A",
                'salary': "N/A"
            }
    
    def extract_skills_from_description(self, description: str) -> str:
        """Extract relevant skills from job description"""
        if not description:
            return "N/A"
        
        # Common tech skills patterns
        skill_patterns = [
            r'\b(?:React|Angular|Vue\.?js|JavaScript|TypeScript|Node\.?js|Python|Java|Go|Rust|Scala|Kotlin)\b',
            r'\b(?:AWS|Azure|GCP|Docker|Kubernetes|Jenkins|Git|SQL|NoSQL|MongoDB|PostgreSQL)\b',
            r'\b(?:Machine Learning|ML|AI|TensorFlow|PyTorch|Pandas|NumPy|Spark|Hadoop)\b',
            r'\b(?:HTML|CSS|SASS|LESS|Bootstrap|Tailwind|Material-UI|Redux|GraphQL|REST)\b'
        ]
        
        found_skills = []
        for pattern in skill_patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            found_skills.extend(matches)
        
        return ", ".join(list(set(found_skills))[:10]) if found_skills else "N/A"
    
    def extract_experience_from_description(self, description: str) -> str:
        """Extract experience requirements from job description"""
        if not description:
            return "N/A"
        
        exp_patterns = [
            r'(\d+)[\s\-\+]*(?:to|-)[\s]*(\d+)[\s]*years?',
            r'(\d+)\+[\s]*years?',
            r'(\d+)[\s]*years?[\s]*(?:of[\s]*)?experience',
            r'minimum[\s]*(\d+)[\s]*years?',
            r'at least[\s]*(\d+)[\s]*years?'
        ]
        
        for pattern in exp_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return "N/A"
    
    def extract_salary_from_description(self, description: str) -> str:
        """Extract salary information from job description"""
        if not description:
            return "N/A"
        
        salary_patterns = [
            r'₹[\s]*(\d+(?:,\d+)*(?:\.\d+)?)[\s]*(?:lakh|L|LPA|per annum)',
            r'(\d+(?:\.\d+)?)[\s]*(?:lakh|L|LPA)',
            r'\$[\s]*(\d+(?:,\d+)*(?:\.\d+)?k?)',
            r'salary[\s]*:[\s]*₹?[\s]*(\d+(?:,\d+)*(?:\.\d+)?)'
        ]
        
        for pattern in salary_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return "N/A"
    
    def filter_gcc_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Filter jobs to only include GCC companies"""
        gcc_jobs = []
        
        for job in jobs:
            company_name = job.get('company', '')
            is_gcc, hq_location = self.company_verifier.is_gcc_company(company_name)
            
            if is_gcc:
                job['company_hq'] = hq_location
                job['is_gcc'] = True
                gcc_jobs.append(job)
                logger.info(f"✓ GCC Job found: {job['title']} at {company_name}")
            else:
                logger.debug(f"✗ Not GCC: {company_name}")
        
        return gcc_jobs
    
    def search_all_tech_roles(self) -> List[Dict]:
        """Search for all tech roles and return GCC jobs"""
        all_jobs = []
        
        # Group similar keywords to avoid duplicate searches
        keyword_groups = [
            "software engineer developer",
            "frontend react angular vue",
            "backend python java node.js",
            "fullstack full stack",
            "devops sre cloud engineer",
            "data scientist machine learning",
            "mobile developer ios android",
            "qa automation test engineer"
        ]
        
        for keywords in keyword_groups:
            logger.info(f"\n🔍 Searching for: {keywords}")
            jobs = self.scrape_job_listings(keywords, max_pages=3)
            
            if jobs:
                gcc_jobs = self.filter_gcc_jobs(jobs)
                all_jobs.extend(gcc_jobs)
                logger.info(f"Found {len(gcc_jobs)} GCC jobs for '{keywords}'")
            
            # Rate limiting between searches
            time.sleep(random.uniform(3, 6))
        
        # Remove duplicates based on job URL
        unique_jobs = []
        seen_urls = set()
        
        for job in all_jobs:
            job_url = job.get('job_link', '')
            if job_url not in seen_urls:
                seen_urls.add(job_url)
                unique_jobs.append(job)
        
        logger.info(f"\n📊 Total unique GCC jobs found: {len(unique_jobs)}")
        return unique_jobs
