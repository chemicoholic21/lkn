"""
Email Notifier for LinkedIn Job Scraper
Handles email notifications for new job postings
"""

import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
import logging
from typing import List, Dict, Any
from datetime import datetime

class EmailNotifier:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.email_address = os.getenv('EMAIL_ADDRESS')
        self.email_password = os.getenv('EMAIL_PASSWORD')
        self.recipients = [r.strip() for r in os.getenv('NOTIFICATION_RECIPIENTS', '').split(',') if r.strip()]
        self.enabled = os.getenv('ENABLE_EMAIL_NOTIFICATIONS', 'false').lower() == 'true'
        
        if self.enabled and not all([self.email_address, self.email_password]):
            self.logger.warning("❌ Email credentials not configured properly")
            self.enabled = False
    
    def send_job_alert(self, jobs: List[Dict[str, Any]], sheets_url: str = "") -> bool:
        """Send email notification for new jobs"""
        if not self.enabled or not jobs:
            return False
        
        try:
            # Create email content
            subject = f"🚨 {len(jobs)} New GCC Tech Jobs in Bengaluru - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            
            html_content = self.create_html_email(jobs, sheets_url)
            text_content = self.create_text_email(jobs, sheets_url)
            
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.email_address
            message["To"] = ", ".join(self.recipients)
            
            # Add content
            text_part = MIMEText(text_content, "plain")
            html_part = MIMEText(html_content, "html")
            
            message.attach(text_part)
            message.attach(html_part)
            
            # Send email
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.email_address, self.email_password)
                server.sendmail(self.email_address, self.recipients, message.as_string())
            
            self.logger.info(f"✅ Email notification sent to {len(self.recipients)} recipients")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to send email notification: {str(e)}")
            return False
    
    def create_html_email(self, jobs: List[Dict[str, Any]], sheets_url: str) -> str:
        """Create HTML email content"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 0; background-color: #f4f4f4; }}
                .container {{ max-width: 800px; margin: 0 auto; background-color: white; }}
                .header {{ background-color: #0077b5; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; }}
                .job-card {{ border: 1px solid #ddd; margin: 15px 0; padding: 15px; border-radius: 8px; background-color: #f9f9f9; }}
                .company-name {{ color: #0077b5; font-weight: bold; font-size: 18px; margin-bottom: 8px; }}
                .job-title {{ color: #333; font-size: 16px; margin: 5px 0; font-weight: 600; }}
                .job-details {{ color: #666; font-size: 14px; line-height: 1.4; }}
                .apply-btn {{ background-color: #0077b5; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 10px 0; }}
                .footer {{ text-align: center; color: #666; margin-top: 30px; padding: 20px; background-color: #f9f9f9; }}
                .sheets-link {{ background-color: #34a853; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 20px 0; }}
                .summary {{ background-color: #e8f4fd; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                .emoji {{ font-size: 1.2em; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚨 New GCC Tech Jobs Alert</h1>
                    <p>Fresh opportunities from Global Capability Centers in Bengaluru</p>
                    <p>{datetime.now().strftime('%A, %B %d, %Y at %I:%M %p')}</p>
                </div>
                
                <div class="content">
                    <div class="summary">
                        <h2>📊 Summary: {len(jobs)} New Jobs Found</h2>
                        <p><strong>🎯 All jobs posted within the last 30 minutes</strong></p>
                        <p><strong>📍 Location:</strong> Bengaluru, India</p>
                        <p><strong>🏢 Type:</strong> Global Capability Centers</p>
                    </div>
                    
                    {self.create_sheets_link_html(sheets_url)}
                    
                    <h3>🔥 Latest Job Postings:</h3>
        """
        
        for i, job in enumerate(jobs, 1):
            skills = job.get('skills_required', [])
            if isinstance(skills, list):
                skills_text = ', '.join(skills)
            else:
                skills_text = str(skills) if skills else 'Not specified'
            
            html += f"""
                <div class="job-card">
                    <div class="company-name">🏢 {job.get('company_name', 'Unknown Company')}</div>
                    <div class="job-title">📋 {job.get('job_title', 'Unknown Position')}</div>
                    <div class="job-details">
                        <p><strong>🌍 HQ:</strong> {job.get('company_hq', 'N/A')}</p>
                        <p><strong>⏰ Posted:</strong> {job.get('posted_time', 'Recently')}</p>
                        <p><strong>💼 Experience:</strong> {job.get('experience_required', 'Not specified')}</p>
                        <p><strong>🛠️ Skills:</strong> {skills_text}</p>
                        <p><strong>💰 Salary:</strong> {job.get('salary_range', 'Not disclosed')}</p>
                        <p><strong>📝 Description:</strong> {job.get('job_description', '')[:200]}{'...' if len(job.get('job_description', '')) > 200 else ''}</p>
                    </div>
                    <a href="{job.get('application_link', '#')}" class="apply-btn" target="_blank">Apply Now on LinkedIn</a>
                </div>
            """
        
        html += f"""
                </div>
                
                <div class="footer">
                    <p>🤖 Automated by LinkedIn GCC Job Scraper</p>
                    <p>⏰ Next scan in 30 minutes</p>
                    <p><em>This is an automated message. Jobs are updated in real-time to Google Sheets.</em></p>
                    <p>💡 <strong>Tip:</strong> Check the Google Sheets link above for the most up-to-date job listings!</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def create_text_email(self, jobs: List[Dict[str, Any]], sheets_url: str) -> str:
        """Create plain text email content"""
        text = f"""
🚨 NEW GCC TECH JOBS ALERT - BENGALURU 🚨

📅 {datetime.now().strftime('%A, %B %d, %Y at %I:%M %p')}
📊 Found {len(jobs)} fresh job opportunities
🎯 All jobs posted within the last 30 minutes
📍 Location: Bengaluru, India
🏢 Type: Global Capability Centers

{f"📊 Google Sheets: {sheets_url}" if sheets_url else ""}

🔥 LATEST JOB POSTINGS:
{'=' * 60}

"""
        
        for i, job in enumerate(jobs, 1):
            skills = job.get('skills_required', [])
            if isinstance(skills, list):
                skills_text = ', '.join(skills)
            else:
                skills_text = str(skills) if skills else 'Not specified'
                
            text += f"""
{i}. {job.get('company_name', 'Unknown Company')}
   📋 Position: {job.get('job_title', 'Unknown Position')}
   🌍 HQ: {job.get('company_hq', 'N/A')}
   ⏰ Posted: {job.get('posted_time', 'Recently')}
   💼 Experience: {job.get('experience_required', 'Not specified')}
   🛠️ Skills: {skills_text}
   💰 Salary: {job.get('salary_range', 'Not disclosed')}
   🔗 Apply: {job.get('application_link', 'N/A')}

{'-' * 60}
"""
        
        text += f"""

🤖 Automated by LinkedIn GCC Job Scraper
⏰ Next scan in 30 minutes
📧 This is an automated notification
💡 Tip: Check the Google Sheets link above for real-time updates!

Happy job hunting! 🎯
        """
        
        return text
    
    def create_sheets_link_html(self, sheets_url: str) -> str:
        """Create Google Sheets link HTML"""
        if sheets_url:
            return f"""
                <div style="text-align: center; margin: 20px 0;">
                    <a href="{sheets_url}" class="sheets-link" target="_blank">
                        📊 View All Jobs in Google Sheets
                    </a>
                    <p style="color: #666; font-size: 14px;">Real-time updates • Sortable • Filterable</p>
                </div>
            """
        return ""
    
    def send_test_email(self) -> bool:
        """Send a test email to verify configuration"""
        if not self.enabled:
            return False
        
        test_jobs = [{
            'company_name': 'Microsoft',
            'job_title': 'Senior Software Engineer (Test)',
            'company_hq': 'USA',
            'posted_time': 'Just now',
            'experience_required': '3-5 years',
            'skills_required': ['Python', 'React', 'Node.js'],
            'salary_range': '25-35 LPA',
            'application_link': 'https://linkedin.com/test',
            'job_description': 'This is a test job posting to verify email notifications are working correctly.'
        }]
        
        return self.send_job_alert(test_jobs, "https://docs.google.com/spreadsheets/test")
