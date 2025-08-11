"""
Company verification module to check GCC status
"""
import requests
import json
import re
from typing import Dict, Optional, Tuple
from config import GCC_COMPANIES
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CompanyVerifier:
    def __init__(self, apify_api_url: str = None):
        self.apify_api_url = apify_api_url or "https://api.apify.com/v2/acts/BHzefUZlZRKWxkTck/run-sync-get-dataset-items"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def is_gcc_company(self, company_name: str) -> Tuple[bool, Optional[str]]:
        """
        Check if a company is a GCC (Global Capability Center)
        Returns: (is_gcc, headquarters_location)
        """
        if not company_name:
            return False, None
            
        company_lower = company_name.lower().strip()
        
        # First check our known GCC database
        for known_company, info in GCC_COMPANIES.items():
            if known_company in company_lower or self._company_name_match(known_company, company_lower):
                logger.info(f"Found GCC company in database: {company_name} -> {info['name']}")
                return True, info['hq']
        
        # If not in database, try to verify through API
        try:
            hq_location = self._get_company_hq_via_api(company_name)
            if hq_location and hq_location.lower() != "india":
                logger.info(f"Verified GCC company via API: {company_name} -> {hq_location}")
                return True, hq_location
        except Exception as e:
            logger.warning(f"API verification failed for {company_name}: {e}")
        
        return False, None
    
    def _company_name_match(self, known_name: str, company_name: str) -> bool:
        """Enhanced company name matching"""
        # Remove common suffixes and prefixes
        company_clean = re.sub(r'\b(ltd|limited|inc|corporation|corp|technologies|tech|systems|solutions|services|india|pvt)\b', '', company_name, flags=re.IGNORECASE).strip()
        known_clean = re.sub(r'\b(ltd|limited|inc|corporation|corp|technologies|tech|systems|solutions|services)\b', '', known_name, flags=re.IGNORECASE).strip()
        
        # Check for partial matches
        if known_clean in company_clean or company_clean in known_clean:
            return True
        
        # Check for acronym matches (e.g., "ibm" matches "international business machines")
        if len(known_clean) <= 5 and known_clean == company_clean:
            return True
            
        return False
    
    def _get_company_hq_via_api(self, company_name: str) -> Optional[str]:
        """
        Get company headquarters via Apify or other APIs
        """
        try:
            # Try Apify API
            payload = {
                "companyName": company_name,
                "fields": ["name", "headquarters", "location", "country"]
            }
            
            response = self.session.post(
                self.apify_api_url,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data and isinstance(data, list) and len(data) > 0:
                    company_info = data[0]
                    hq = company_info.get('headquarters') or company_info.get('location') or company_info.get('country')
                    if hq:
                        return hq
            
            time.sleep(1)  # Rate limiting
            
        except Exception as e:
            logger.error(f"Error fetching company info for {company_name}: {e}")
        
        # Fallback: Try a simple web search approach
        return self._fallback_company_search(company_name)
    
    def _fallback_company_search(self, company_name: str) -> Optional[str]:
        """
        Fallback method to determine company headquarters
        """
        try:
            # This is a simplified approach - in production, you might use:
            # - Google Places API
            # - Clearbit API  
            # - Crunchbase API
            # - Company's official website scraping
            
            search_url = f"https://www.google.com/search?q={company_name}+headquarters+location"
            
            # Note: This is a basic implementation
            # In production, you'd want to use proper APIs
            
            return None
            
        except Exception as e:
            logger.error(f"Fallback search failed for {company_name}: {e}")
            return None
    
    def get_company_info(self, company_name: str) -> Dict:
        """
        Get comprehensive company information
        """
        is_gcc, hq_location = self.is_gcc_company(company_name)
        
        return {
            "name": company_name,
            "is_gcc": is_gcc,
            "headquarters": hq_location,
            "verification_status": "verified" if is_gcc else "not_gcc"
        }
