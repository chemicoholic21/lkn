"""
Google Sheets Manager for LinkedIn Job Scraper
Handles all Google Sheets operations including job updates and formatting
"""

import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from datetime import datetime
import logging
import os
from typing import List, Dict, Any
import json

class GoogleSheetsManager:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.credentials_file = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE', 'credentials.json')
        self.spreadsheet_id = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
        self.worksheet_name = os.getenv('GOOGLE_SHEETS_WORKSHEET_NAME', 'GCC_Jobs_Bengaluru')
        self.client = None
        self.worksheet = None
        self.setup_sheets()
    
    def setup_sheets(self):
        """Initialize Google Sheets connection"""
        try:
            if not os.path.exists(self.credentials_file):
                self.logger.warning(f"Google Sheets credentials file not found: {self.credentials_file}")
                print(f"⚠️ Google Sheets credentials file not found. Please follow setup guide.")
                return False
            
            # Define the scope
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            
            # Load credentials
            credentials = Credentials.from_service_account_file(
                self.credentials_file, scopes=scope
            )
            
            # Initialize client
            self.client = gspread.authorize(credentials)
            
            # Open spreadsheet
            if self.spreadsheet_id:
                spreadsheet = self.client.open_by_key(self.spreadsheet_id)
            else:
                # Create new spreadsheet if ID not provided
                spreadsheet = self.client.create('GCC Jobs Bengaluru - LinkedIn Scraper')
                self.logger.info(f"Created new spreadsheet: {spreadsheet.url}")
                print(f"📊 New Google Sheet created: {spreadsheet.url}")
                print(f"🔧 Add this to your .env file: GOOGLE_SHEETS_SPREADSHEET_ID={spreadsheet.id}")
            
            # Get or create worksheet
            try:
                self.worksheet = spreadsheet.worksheet(self.worksheet_name)
            except gspread.WorksheetNotFound:
                self.worksheet = spreadsheet.add_worksheet(
                    title=self.worksheet_name, 
                    rows=1000, 
                    cols=12
                )
                self.setup_headers()
            
            self.logger.info("✅ Google Sheets connection established")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to setup Google Sheets: {str(e)}")
            print(f"❌ Google Sheets setup failed: {str(e)}")
            return False
    
    def setup_headers(self):
        """Setup column headers in the worksheet"""
        headers = [
            'Company Name',
            'Job Title', 
            'Job Description',
            'Posted Time',
            'Posted Date',
            'Location',
            'Experience Required',
            'Skills Required',
            'Salary Range',
            'Application Link',
            'Company HQ',
            'Scraped At'
        ]
        
        try:
            self.worksheet.update('A1:L1', [headers])
            
            # Format headers
            self.worksheet.format('A1:L1', {
                'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.9},
                'textFormat': {'bold': True, 'foregroundColor': {'red': 1, 'green': 1, 'blue': 1}},
                'horizontalAlignment': 'CENTER'
            })
            
            # Set column widths
            self.worksheet.columns_auto_resize(0, 11)
            
            self.logger.info("✅ Headers setup complete")
            
        except Exception as e:
            self.logger.error(f"❌ Failed to setup headers: {str(e)}")
    
    def add_jobs(self, jobs: List[Dict[str, Any]]) -> bool:
        """Add new jobs to the spreadsheet"""
        if not self.worksheet or not jobs:
            return False
        
        try:
            # Get existing job links to avoid duplicates
            existing_data = self.worksheet.get_all_records()
            existing_links = {row.get('Application Link', '') for row in existing_data}
            
            new_jobs = []
            for job in jobs:
                if job.get('application_link', '') not in existing_links:
                    # Format job data for sheets
                    row_data = [
                        job.get('company_name', ''),
                        job.get('job_title', ''),
                        job.get('job_description', '')[:500] + '...' if len(job.get('job_description', '')) > 500 else job.get('job_description', ''),
                        job.get('posted_time', ''),
                        job.get('posted_date', datetime.now().strftime('%Y-%m-%d')),
                        'Bengaluru',  # Always Bengaluru as per requirement
                        job.get('experience_required', ''),
                        ', '.join(job.get('skills_required', [])) if isinstance(job.get('skills_required'), list) else job.get('skills_required', ''),
                        job.get('salary_range', ''),
                        job.get('application_link', ''),
                        job.get('company_hq', ''),
                        datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    ]
                    new_jobs.append(row_data)
            
            if new_jobs:
                # Append new jobs
                self.worksheet.append_rows(new_jobs)
                
                # Sort by Posted Date (newest first) - Get all data and sort
                all_data = self.worksheet.get_all_values()
                if len(all_data) > 1:  # If there's data beyond headers
                    header = all_data[0]
                    data_rows = all_data[1:]
                    
                    # Sort by Posted Date column (index 4) in descending order
                    try:
                        data_rows.sort(key=lambda x: datetime.strptime(x[4], '%Y-%m-%d') if x[4] else datetime.min, reverse=True)
                        
                        # Clear and update all data
                        self.worksheet.clear()
                        self.worksheet.update('A1', [header] + data_rows)
                        
                        # Re-format headers
                        self.worksheet.format('A1:L1', {
                            'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.9},
                            'textFormat': {'bold': True, 'foregroundColor': {'red': 1, 'green': 1, 'blue': 1}},
                            'horizontalAlignment': 'CENTER'
                        })
                    except Exception as sort_error:
                        self.logger.warning(f"Failed to sort data: {sort_error}")
                
                self.logger.info(f"✅ Added {len(new_jobs)} new jobs to Google Sheets")
                return True
            else:
                self.logger.info("ℹ️ No new jobs to add (all duplicates)")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Failed to add jobs to Google Sheets: {str(e)}")
            return False
    
    def get_sheet_url(self) -> str:
        """Get the URL of the Google Sheet"""
        if self.spreadsheet_id:
            return f"https://docs.google.com/spreadsheets/d/{self.spreadsheet_id}"
        return ""
    
    def clear_old_jobs(self, days_to_keep: int = 7):
        """Remove jobs older than specified days"""
        try:
            if not self.worksheet:
                return
            
            all_records = self.worksheet.get_all_records()
            cutoff_date = datetime.now().date() - pd.Timedelta(days=days_to_keep)
            
            rows_to_delete = []
            for i, record in enumerate(all_records, start=2):  # Start from row 2 (after headers)
                try:
                    posted_date = datetime.strptime(record.get('Posted Date', ''), '%Y-%m-%d').date()
                    if posted_date < cutoff_date:
                        rows_to_delete.append(i)
                except:
                    continue
            
            # Delete rows in reverse order
            for row_num in reversed(rows_to_delete):
                self.worksheet.delete_rows(row_num)
            
            if rows_to_delete:
                self.logger.info(f"🗑️ Cleaned up {len(rows_to_delete)} old job postings")
                
        except Exception as e:
            self.logger.error(f"❌ Failed to clean old jobs: {str(e)}")
    
    def get_job_count(self) -> int:
        """Get total number of jobs in the sheet"""
        try:
            if not self.worksheet:
                return 0
            return len(self.worksheet.get_all_records())
        except:
            return 0
