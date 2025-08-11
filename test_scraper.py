"""
Test script to verify the LinkedIn GCC Job Scraper functionality
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from company_verifier import CompanyVerifier
from linkedin_scraper import LinkedInJobScraper
from output_formatter import JobOutputFormatter
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_company_verifier():
    """Test the company verification module"""
    print("🧪 Testing Company Verifier...")
    
    verifier = CompanyVerifier()
    
    # Test known GCC companies
    test_companies = [
        "Microsoft",
        "Google", 
        "Amazon",
        "SAP",
        "Infosys",  # Should not be GCC (Indian company)
        "TCS",      # Should not be GCC (Indian company)
        "Wipro"     # Should not be GCC (Indian company)
    ]
    
    for company in test_companies:
        is_gcc, hq = verifier.is_gcc_company(company)
        status = "✅ GCC" if is_gcc else "❌ Not GCC"
        print(f"  {company}: {status} (HQ: {hq})")
    
    print("✅ Company Verifier test completed\n")

def test_output_formatter():
    """Test the output formatter"""
    print("🧪 Testing Output Formatter...")
    
    formatter = JobOutputFormatter()
    
    # Sample job data
    sample_jobs = [
        {
            'company': 'Microsoft',
            'company_hq': 'USA',
            'title': 'Senior Software Engineer',
            'posted_time': '15 minutes ago',
            'job_link': 'https://linkedin.com/jobs/view/123',
            'location': 'Bengaluru',
            'details': {
                'experience': '5-8 years',
                'skills': 'React, TypeScript, Node.js',
                'description': 'Exciting opportunity to work on cutting-edge technology...',
                'salary': '25-35 LPA'
            }
        },
        {
            'company': 'Google',
            'company_hq': 'USA', 
            'title': 'Machine Learning Engineer',
            'posted_time': '8 minutes ago',
            'job_link': 'https://linkedin.com/jobs/view/456',
            'location': 'Bengaluru',
            'details': {
                'experience': '3-5 years',
                'skills': 'Python, TensorFlow, PyTorch',
                'description': 'Join our AI team to build next-generation ML models...',
                'salary': '30-40 LPA'
            }
        }
    ]
    
    # Test table formatting
    print("📊 Table format:")
    table_output = formatter.format_jobs_table(sample_jobs)
    print(table_output)
    
    # Test summary
    formatter.print_summary(sample_jobs)
    
    print("✅ Output Formatter test completed\n")

def test_scraper_basic():
    """Test basic scraper functionality (without actually scraping)"""
    print("🧪 Testing LinkedIn Scraper (basic functions)...")
    
    scraper = LinkedInJobScraper(max_job_age_minutes=30)
    
    # Test URL building
    test_url = scraper.build_search_url("software engineer", 0)
    print(f"  Sample search URL: {test_url}")
    
    # Test time parsing
    test_times = ["15 minutes ago", "2 hours ago", "1 day ago", "just now"]
    for time_str in test_times:
        is_recent = scraper.is_job_recent({'posted_time': time_str})
        status = "✅ Recent" if is_recent else "❌ Too old"
        print(f"  '{time_str}': {status}")
    
    print("✅ LinkedIn Scraper basic test completed\n")

def main():
    """Run all tests"""
    print("""
🚀 LinkedIn GCC Job Scraper - Test Suite 🚀
============================================
""")
    
    try:
        # Run tests
        test_company_verifier()
        test_output_formatter()
        test_scraper_basic()
        
        print("🎉 All tests completed successfully!")
        print("\n💡 To run a real job search, use:")
        print("   python main.py")
        print("   python main.py --mode monitor")
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
