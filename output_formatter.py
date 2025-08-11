"""
Output formatter for job results
"""
import pandas as pd
from typing import List, Dict
from tabulate import tabulate
from datetime import datetime
import json
from colorama import init, Fore, Back, Style
import logging

# Initialize colorama for Windows
init()

logger = logging.getLogger(__name__)

class JobOutputFormatter:
    def __init__(self):
        self.colors = {
            'header': Fore.CYAN + Style.BRIGHT,
            'company': Fore.GREEN + Style.BRIGHT,
            'title': Fore.YELLOW,
            'recent': Fore.RED + Style.BRIGHT,
            'normal': Fore.WHITE,
            'reset': Style.RESET_ALL
        }
    
    def format_jobs_table(self, jobs: List[Dict]) -> str:
        """Format jobs as a beautiful table"""
        if not jobs:
            return f"{self.colors['recent']}No GCC jobs found in the last 30 minutes.{self.colors['reset']}"
        
        # Prepare data for table
        table_data = []
        for job in jobs:
            # Get additional details if available
            details = job.get('details', {})
            
            row = [
                job.get('company', 'N/A'),
                job.get('company_hq', 'N/A'),
                job.get('title', 'N/A')[:50] + ('...' if len(job.get('title', '')) > 50 else ''),
                details.get('experience', 'N/A'),
                details.get('skills', 'N/A')[:30] + ('...' if len(details.get('skills', '')) > 30 else ''),
                job.get('posted_time', 'N/A'),
                job.get('job_link', 'N/A')[:50] + '...' if job.get('job_link', '') else 'N/A',
                details.get('description', 'N/A')[:100] + ('...' if len(details.get('description', '')) > 100 else ''),
                details.get('salary', 'N/A')
            ]
            table_data.append(row)
        
        headers = [
            'Company', 'HQ Location', 'Job Title', 'Experience', 
            'Skills', 'Posted Time', 'Application Link', 
            'Job Description Summary', 'Salary Range'
        ]
        
        # Create formatted table
        table = tabulate(
            table_data, 
            headers=headers, 
            tablefmt='grid',
            maxcolwidths=[15, 10, 25, 10, 20, 12, 25, 40, 15]
        )
        
        # Add colors and header
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        header = f"""
{self.colors['header']}{'='*120}
🚀 LATEST TECH JOBS FROM GCC COMPANIES IN BENGALURU 🚀
Posted < 30 minutes ago | Scraped at: {current_time}
Total Jobs Found: {len(jobs)}
{'='*120}{self.colors['reset']}
"""
        
        return header + "\n" + table + "\n"
    
    def format_jobs_json(self, jobs: List[Dict]) -> str:
        """Format jobs as JSON"""
        output = {
            "timestamp": datetime.now().isoformat(),
            "total_jobs": len(jobs),
            "jobs": jobs
        }
        return json.dumps(output, indent=2, ensure_ascii=False)
    
    def format_jobs_csv(self, jobs: List[Dict]) -> str:
        """Format jobs as CSV"""
        if not jobs:
            return "No jobs found"
        
        # Flatten job data for CSV
        flattened_jobs = []
        for job in jobs:
            details = job.get('details', {})
            flat_job = {
                'Company Name': job.get('company', 'N/A'),
                'Company HQ Location': job.get('company_hq', 'N/A'),
                'Job Title': job.get('title', 'N/A'),
                'Required Experience': details.get('experience', 'N/A'),
                'Skills Required': details.get('skills', 'N/A'),
                'Posted Time': job.get('posted_time', 'N/A'),
                'Application Link': job.get('job_link', 'N/A'),
                'Job Description Summary': details.get('description', 'N/A'),
                'Salary Range': details.get('salary', 'N/A'),
                'Location': job.get('location', 'N/A'),
                'Scraped At': job.get('scraped_at', 'N/A')
            }
            flattened_jobs.append(flat_job)
        
        df = pd.DataFrame(flattened_jobs)
        return df.to_csv(index=False)
    
    def save_results(self, jobs: List[Dict], filename_prefix: str = "gcc_jobs"):
        """Save results in multiple formats"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save as JSON
        json_filename = f"{filename_prefix}_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            f.write(self.format_jobs_json(jobs))
        
        # Save as CSV
        csv_filename = f"{filename_prefix}_{timestamp}.csv"
        with open(csv_filename, 'w', encoding='utf-8') as f:
            f.write(self.format_jobs_csv(jobs))
        
        # Save as text table
        txt_filename = f"{filename_prefix}_{timestamp}.txt"
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write(self.format_jobs_table(jobs))
        
        logger.info(f"Results saved as: {json_filename}, {csv_filename}, {txt_filename}")
        
        return {
            'json': json_filename,
            'csv': csv_filename,
            'txt': txt_filename
        }
    
    def print_summary(self, jobs: List[Dict]):
        """Print a summary of findings"""
        if not jobs:
            print(f"{self.colors['recent']}❌ No fresh GCC jobs found in Bengaluru{self.colors['reset']}")
            return
        
        print(f"{self.colors['header']}📊 JOB SEARCH SUMMARY{self.colors['reset']}")
        print(f"{self.colors['normal']}Total GCC Jobs Found: {self.colors['company']}{len(jobs)}{self.colors['reset']}")
        
        # Company breakdown
        companies = {}
        for job in jobs:
            company = job.get('company', 'Unknown')
            companies[company] = companies.get(company, 0) + 1
        
        print(f"\n{self.colors['header']}🏢 COMPANIES WITH OPENINGS:{self.colors['reset']}")
        for company, count in sorted(companies.items(), key=lambda x: x[1], reverse=True):
            print(f"  {self.colors['company']}{company}{self.colors['reset']}: {count} job(s)")
        
        # Recent jobs highlight
        recent_jobs = [job for job in jobs if 'minute' in job.get('posted_time', '').lower()]
        if recent_jobs:
            print(f"\n{self.colors['recent']}🔥 SUPER FRESH JOBS (posted in minutes):{self.colors['reset']}")
            for job in recent_jobs[:5]:  # Show top 5 most recent
                print(f"  • {self.colors['title']}{job.get('title', 'N/A')}{self.colors['reset']} at {self.colors['company']}{job.get('company', 'N/A')}{self.colors['reset']} - {job.get('posted_time', 'N/A')}")
    
    def create_alert_message(self, jobs: List[Dict]) -> str:
        """Create an alert message for new job findings"""
        if not jobs:
            return "No new GCC jobs found in Bengaluru"
        
        recent_count = len([job for job in jobs if 'minute' in job.get('posted_time', '').lower()])
        
        message = f"""
🚨 JOB ALERT: {len(jobs)} New GCC Jobs in Bengaluru! 🚨

⏰ {recent_count} posted within minutes
🏢 Companies: {', '.join(set([job.get('company', 'N/A') for job in jobs[:5]]))}
🔗 Check details for application links

Time: {datetime.now().strftime('%H:%M:%S')}
"""
        return message
