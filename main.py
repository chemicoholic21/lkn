"""
Main application for LinkedIn GCC Job Scraper
Continuously monitors for fresh tech jobs from Global Capability Centers in Bengaluru
"""
import os
import sys
import time
import schedule
import logging
from datetime import datetime
from typing import List, Dict
import argparse
from dotenv import load_dotenv

from linkedin_scraper import LinkedInJobScraper
from output_formatter import JobOutputFormatter
from company_verifier import CompanyVerifier

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('gcc_job_scraper.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class GCCJobMonitor:
    def __init__(self, max_job_age_minutes: int = 30):
        self.scraper = LinkedInJobScraper(max_job_age_minutes)
        self.formatter = JobOutputFormatter()
        self.max_job_age_minutes = max_job_age_minutes
        self.last_jobs = []
        
    def run_single_search(self, save_results: bool = True, output_format: str = 'table') -> List[Dict]:
        """Run a single job search and return results"""
        logger.info("🔍 Starting GCC job search in Bengaluru...")
        
        try:
            # Search for jobs
            jobs = self.scraper.search_all_tech_roles()
            
            if jobs:
                # Get detailed information for each job
                logger.info("📝 Fetching detailed job information...")
                for job in jobs:
                    if job.get('job_link') and job['job_link'] != 'N/A':
                        try:
                            details = self.scraper.get_job_details(job['job_link'])
                            job['details'] = details
                        except Exception as e:
                            logger.warning(f"Could not fetch details for {job.get('title', 'N/A')}: {e}")
                            job['details'] = {
                                'description': 'N/A',
                                'skills': 'N/A',
                                'experience': 'N/A',
                                'salary': 'N/A'
                            }
            
            # Format and display results
            if output_format == 'table':
                print(self.formatter.format_jobs_table(jobs))
            elif output_format == 'json':
                print(self.formatter.format_jobs_json(jobs))
            elif output_format == 'csv':
                print(self.formatter.format_jobs_csv(jobs))
            
            # Print summary
            self.formatter.print_summary(jobs)
            
            # Save results if requested
            if save_results and jobs:
                saved_files = self.formatter.save_results(jobs)
                logger.info(f"✅ Results saved to: {saved_files}")
            
            # Check for new jobs since last run
            new_jobs = self.get_new_jobs(jobs)
            if new_jobs:
                alert_msg = self.formatter.create_alert_message(new_jobs)
                logger.info(alert_msg)
            
            self.last_jobs = jobs
            return jobs
            
        except Exception as e:
            logger.error(f"❌ Error during job search: {e}")
            return []
    
    def get_new_jobs(self, current_jobs: List[Dict]) -> List[Dict]:
        """Compare current jobs with last run to find new postings"""
        if not self.last_jobs:
            return current_jobs
        
        last_job_urls = {job.get('job_link', '') for job in self.last_jobs}
        new_jobs = [job for job in current_jobs if job.get('job_link', '') not in last_job_urls]
        
        return new_jobs
    
    def run_continuous_monitoring(self, interval_minutes: int = 5):
        """Run continuous monitoring for new job postings"""
        logger.info(f"🚀 Starting continuous GCC job monitoring (every {interval_minutes} minutes)")
        logger.info(f"📍 Location: Bengaluru, India")
        logger.info(f"⏰ Job age limit: {self.max_job_age_minutes} minutes")
        logger.info("="*80)
        
        # Schedule the job search
        schedule.every(interval_minutes).minutes.do(self.scheduled_job_search)
        
        # Run initial search
        self.run_single_search()
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(30)  # Check every 30 seconds
                
        except KeyboardInterrupt:
            logger.info("\n🛑 Monitoring stopped by user")
        except Exception as e:
            logger.error(f"❌ Error in continuous monitoring: {e}")
    
    def scheduled_job_search(self):
        """Scheduled job search for continuous monitoring"""
        logger.info(f"\n⏰ Scheduled search at {datetime.now().strftime('%H:%M:%S')}")
        jobs = self.run_single_search(save_results=True)
        
        if jobs:
            # Check for super fresh jobs (posted in last 10 minutes)
            super_fresh = [job for job in jobs 
                          if 'minute' in job.get('posted_time', '').lower()]
            
            if super_fresh:
                logger.info(f"🔥 ALERT: {len(super_fresh)} super fresh jobs found!")
                for job in super_fresh:
                    logger.info(f"   🚨 {job.get('title', 'N/A')} at {job.get('company', 'N/A')}")

def main():
    """Main function with CLI interface"""
    parser = argparse.ArgumentParser(description='LinkedIn GCC Job Scraper for Bengaluru')
    
    parser.add_argument('--mode', choices=['single', 'monitor'], default='single',
                       help='Run mode: single search or continuous monitoring')
    
    parser.add_argument('--max-age', type=int, default=30,
                       help='Maximum job age in minutes (default: 30)')
    
    parser.add_argument('--interval', type=int, default=5,
                       help='Monitoring interval in minutes (default: 5)')
    
    parser.add_argument('--output', choices=['table', 'json', 'csv'], default='table',
                       help='Output format (default: table)')
    
    parser.add_argument('--no-save', action='store_true',
                       help='Do not save results to files')
    
    parser.add_argument('--companies', nargs='+',
                       help='Specific companies to search for (optional)')
    
    args = parser.parse_args()
    
    # Initialize monitor
    monitor = GCCJobMonitor(max_job_age_minutes=args.max_age)
    
    # Print welcome message
    print(f"""
🚀 LinkedIn GCC Job Scraper for Bengaluru 🚀
{'='*60}
Mode: {args.mode}
Max Job Age: {args.max_age} minutes
Output Format: {args.output}
{'='*60}
""")
    
    try:
        if args.mode == 'single':
            # Single search
            jobs = monitor.run_single_search(
                save_results=not args.no_save,
                output_format=args.output
            )
            
            if jobs:
                print(f"\n✅ Search completed! Found {len(jobs)} GCC jobs.")
            else:
                print("\n❌ No GCC jobs found matching criteria.")
                
        elif args.mode == 'monitor':
            # Continuous monitoring
            monitor.run_continuous_monitoring(interval_minutes=args.interval)
            
    except KeyboardInterrupt:
        print("\n🛑 Search interrupted by user")
    except Exception as e:
        logger.error(f"❌ Application error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
