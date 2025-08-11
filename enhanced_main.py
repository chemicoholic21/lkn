"""
Enhanced Main application for LinkedIn GCC Job Scraper
Includes Google Sheets integration, email notifications, and continuous monitoring
"""
import argparse
import schedule
import time
import logging
from datetime import datetime
import signal
import sys
import os
from colorama import init, Fore, Style
from dotenv import load_dotenv

from linkedin_scraper import LinkedInJobScraper
from google_sheets_manager import GoogleSheetsManager
from email_notifier import EmailNotifier
from output_formatter import JobOutputFormatter

# Load environment variables
load_dotenv()

# Initialize colorama
init()

class EnhancedGCCJobMonitor:
    def __init__(self):
        self.setup_logging()
        self.scraper = LinkedInJobScraper()
        self.sheets_manager = GoogleSheetsManager() if os.getenv('ENABLE_GOOGLE_SHEETS', 'false').lower() == 'true' else None
        self.email_notifier = EmailNotifier()
        self.formatter = JobOutputFormatter()
        self.running = True
        self.total_jobs_found = 0
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('enhanced_gcc_job_monitor.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        print(f"\n{Fore.YELLOW}📋 Shutting down gracefully...{Style.RESET_ALL}")
        self.running = False
        sys.exit(0)
    
    def run_single_scan(self):
        """Run a single job scan"""
        print(f"\n{Fore.BLUE}🔍 Starting GCC job scan at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Style.RESET_ALL}")
        
        try:
            # Scrape jobs using the existing scraper
            jobs = self.scraper.search_all_tech_roles()
            
            if not jobs:
                print(f"{Fore.YELLOW}ℹ️ No new GCC jobs found in this scan{Style.RESET_ALL}")
                return
            
            self.total_jobs_found += len(jobs)
            print(f"{Fore.GREEN}✅ Found {len(jobs)} fresh GCC jobs!{Style.RESET_ALL}")
            
            # Display results
            self.formatter.display_jobs(jobs)
            
            # Update Google Sheets
            if self.sheets_manager:
                success = self.sheets_manager.add_jobs(jobs)
                if success:
                    print(f"{Fore.GREEN}📊 Google Sheets updated successfully{Style.RESET_ALL}")
                    sheets_url = self.sheets_manager.get_sheet_url()
                    print(f"{Fore.CYAN}🔗 View jobs: {sheets_url}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}⚠️ Google Sheets update failed or no new jobs{Style.RESET_ALL}")
            
            # Send email notification
            if len(jobs) > 0:
                sheets_url = self.sheets_manager.get_sheet_url() if self.sheets_manager else ""
                email_sent = self.email_notifier.send_job_alert(jobs, sheets_url)
                if email_sent:
                    print(f"{Fore.GREEN}📧 Email notifications sent{Style.RESET_ALL}")
                elif self.email_notifier.enabled:
                    print(f"{Fore.YELLOW}⚠️ Email notification failed{Style.RESET_ALL}")
            
            # Save to files
            self.formatter.save_to_files(jobs)
            print(f"{Fore.BLUE}💾 Results saved to files{Style.RESET_ALL}")
            
        except Exception as e:
            self.logger.error(f"Error during job scan: {str(e)}")
            print(f"{Fore.RED}❌ Scan failed: {str(e)}{Style.RESET_ALL}")
    
    def run_continuous_monitoring(self):
        """Run continuous monitoring every 30 minutes"""
        print(f"{Fore.CYAN}🚀 Starting continuous GCC job monitoring...{Style.RESET_ALL}")
        print(f"{Fore.CYAN}⏰ Scanning every 30 minutes for fresh job postings{Style.RESET_ALL}")
        print(f"{Fore.CYAN}📍 Location: Bengaluru{Style.RESET_ALL}")
        print(f"{Fore.CYAN}🏢 Target: Global Capability Centers{Style.RESET_ALL}")
        print(f"{Fore.CYAN}⌚ Max job age: 30 minutes{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Press Ctrl+C to stop monitoring{Style.RESET_ALL}\n")
        
        # Schedule the job scanning
        schedule.every(30).minutes.do(self.run_single_scan)
        
        # Run initial scan
        self.run_single_scan()
        
        # Continuous monitoring loop
        while self.running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
                # Print status every 10 minutes
                current_time = datetime.now()
                if current_time.minute % 10 == 0 and current_time.second < 30:
                    try:
                        next_run = schedule.next_run()
                        if next_run:
                            time_until_next = next_run - datetime.now()
                            minutes_left = int(time_until_next.total_seconds() / 60)
                            print(f"{Fore.BLUE}📊 Status: {self.total_jobs_found} total jobs found today | Next scan in {minutes_left} minutes{Style.RESET_ALL}")
                    except:
                        pass
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {str(e)}")
                time.sleep(60)
        
        print(f"\n{Fore.GREEN}👋 Monitoring stopped. Total jobs found: {self.total_jobs_found}{Style.RESET_ALL}")
    
    def test_integrations(self):
        """Test Google Sheets and Email integrations"""
        print(f"{Fore.CYAN}🧪 Testing integrations...{Style.RESET_ALL}\n")
        
        # Test Google Sheets
        if self.sheets_manager:
            print(f"{Fore.BLUE}📊 Testing Google Sheets integration...{Style.RESET_ALL}")
            test_job = [{
                'company_name': 'Microsoft Test',
                'job_title': 'Senior Software Engineer (Test)',
                'job_description': 'This is a test job posting to verify Google Sheets integration is working correctly.',
                'posted_time': 'Just now',
                'posted_date': datetime.now().strftime('%Y-%m-%d'),
                'experience_required': '3-5 years',
                'skills_required': ['Python', 'React', 'Testing'],
                'salary_range': '25-35 LPA',
                'application_link': 'https://linkedin.com/test',
                'company_hq': 'USA'
            }]
            
            success = self.sheets_manager.add_jobs(test_job)
            if success:
                print(f"{Fore.GREEN}✅ Google Sheets integration working{Style.RESET_ALL}")
                print(f"{Fore.CYAN}🔗 Sheet URL: {self.sheets_manager.get_sheet_url()}{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}⚠️ Google Sheets test completed (may be duplicate){Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}📊 Google Sheets integration disabled{Style.RESET_ALL}")
        
        # Test Email
        print(f"\n{Fore.BLUE}📧 Testing Email notifications...{Style.RESET_ALL}")
        if self.email_notifier.enabled:
            email_sent = self.email_notifier.send_test_email()
            if email_sent:
                print(f"{Fore.GREEN}✅ Email notifications working{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}⚠️ Email notification test failed{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}📧 Email notifications disabled{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}🧪 Integration testing complete{Style.RESET_ALL}")
        
        # Show current configuration
        print(f"\n{Fore.BLUE}📋 Current Configuration:{Style.RESET_ALL}")
        print(f"Google Sheets: {'✅ Enabled' if self.sheets_manager else '❌ Disabled'}")
        print(f"Email Notifications: {'✅ Enabled' if self.email_notifier.enabled else '❌ Disabled'}")
        if self.sheets_manager:
            print(f"Sheet URL: {self.sheets_manager.get_sheet_url()}")

def main():
    parser = argparse.ArgumentParser(description='Enhanced GCC Job Monitor for Bengaluru')
    parser.add_argument('--mode', choices=['single', 'monitor', 'test'], default='single',
                       help='Run mode: single scan, continuous monitoring, or test integrations')
    
    args = parser.parse_args()
    
    print(f"{Fore.CYAN}🚀 Enhanced LinkedIn GCC Job Scraper{Style.RESET_ALL}")
    print(f"{Fore.CYAN}=" * 50 + Style.RESET_ALL)
    
    monitor = EnhancedGCCJobMonitor()
    
    if args.mode == 'single':
        monitor.run_single_scan()
    elif args.mode == 'monitor':
        monitor.run_continuous_monitoring()
    elif args.mode == 'test':
        monitor.test_integrations()

if __name__ == "__main__":
    main()
