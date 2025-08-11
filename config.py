"""
Configuration module for LinkedIn Job Scraper
"""
import os
from typing import List, Dict

# Known GCC Companies Database
GCC_COMPANIES = {
    "microsoft": {"hq": "USA", "name": "Microsoft"},
    "google": {"hq": "USA", "name": "Google"},
    "amazon": {"hq": "USA", "name": "Amazon"},
    "meta": {"hq": "USA", "name": "Meta"},
    "apple": {"hq": "USA", "name": "Apple"},
    "ibm": {"hq": "USA", "name": "IBM"},
    "oracle": {"hq": "USA", "name": "Oracle"},
    "cisco": {"hq": "USA", "name": "Cisco"},
    "intel": {"hq": "USA", "name": "Intel"},
    "nvidia": {"hq": "USA", "name": "NVIDIA"},
    "salesforce": {"hq": "USA", "name": "Salesforce"},
    "adobe": {"hq": "USA", "name": "Adobe"},
    "vmware": {"hq": "USA", "name": "VMware"},
    "servicenow": {"hq": "USA", "name": "ServiceNow"},
    "sap": {"hq": "Germany", "name": "SAP"},
    "siemens": {"hq": "Germany", "name": "Siemens"},
    "bosch": {"hq": "Germany", "name": "Bosch"},
    "philips": {"hq": "Netherlands", "name": "Philips"},
    "shell": {"hq": "Netherlands", "name": "Shell"},
    "unilever": {"hq": "Netherlands", "name": "Unilever"},
    "ericsson": {"hq": "Sweden", "name": "Ericsson"},
    "nokia": {"hq": "Finland", "name": "Nokia"},
    "spotify": {"hq": "Sweden", "name": "Spotify"},
    "accenture": {"hq": "Ireland", "name": "Accenture"},
    "dell": {"hq": "USA", "name": "Dell Technologies"},
    "hp": {"hq": "USA", "name": "HP Inc."},
    "hpe": {"hq": "USA", "name": "Hewlett Packard Enterprise"},
    "ge": {"hq": "USA", "name": "General Electric"},
    "honeywell": {"hq": "USA", "name": "Honeywell"},
    "3m": {"hq": "USA", "name": "3M"},
    "jpmorgan": {"hq": "USA", "name": "JPMorgan Chase"},
    "goldman": {"hq": "USA", "name": "Goldman Sachs"},
    "morgan": {"hq": "USA", "name": "Morgan Stanley"},
    "barclays": {"hq": "UK", "name": "Barclays"},
    "hsbc": {"hq": "UK", "name": "HSBC"},
    "deutsche": {"hq": "Germany", "name": "Deutsche Bank"},
    "ubs": {"hq": "Switzerland", "name": "UBS"},
    "visa": {"hq": "USA", "name": "Visa"},
    "mastercard": {"hq": "USA", "name": "Mastercard"},
    "paypal": {"hq": "USA", "name": "PayPal"},
    "american express": {"hq": "USA", "name": "American Express"},
    "pwc": {"hq": "UK", "name": "PwC"},
    "ey": {"hq": "UK", "name": "EY"},
    "kpmg": {"hq": "Netherlands", "name": "KPMG"},
    "deloitte": {"hq": "UK", "name": "Deloitte"},
    "mckinsey": {"hq": "USA", "name": "McKinsey & Company"},
    "bcg": {"hq": "USA", "name": "Boston Consulting Group"},
    "bain": {"hq": "USA", "name": "Bain & Company"}
}

# Target Job Keywords
TECH_ROLES = [
    "software engineer", "software developer", "frontend developer", "backend developer",
    "full stack developer", "fullstack developer", "react developer", "angular developer",
    "vue developer", "node.js developer", "python developer", "java developer",
    "devops engineer", "sre", "site reliability engineer", "cloud engineer",
    "data scientist", "machine learning engineer", "ml engineer", "ai engineer",
    "data engineer", "analytics engineer", "software architect", "technical architect",
    "qa engineer", "test engineer", "automation engineer", "mobile developer",
    "ios developer", "android developer", "product manager", "technical product manager",
    "engineering manager", "tech lead", "principal engineer", "senior engineer",
    "javascript developer", "typescript developer", ".net developer", "c# developer",
    "go developer", "rust developer", "scala developer", "kotlin developer",
    "ui developer", "ux engineer", "frontend engineer", "backend engineer"
]

# LinkedIn Search Parameters
LINKEDIN_BASE_URL = "https://www.linkedin.com/jobs/search"
BENGALURU_GEO_ID = "102713980"  # LinkedIn's geo ID for Bengaluru

# User Agents for Web Scraping
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15"
]

# Output Configuration
OUTPUT_COLUMNS = [
    "Company Name",
    "Company HQ Location", 
    "Job Title",
    "Required Experience",
    "Skills Required",
    "Posted Time",
    "Application Link",
    "Job Description Summary",
    "Salary Range"
]
