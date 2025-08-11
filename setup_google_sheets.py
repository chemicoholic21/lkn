"""
Google Sheets Setup Guide for LinkedIn GCC Job Scraper
This script helps you set up Google Sheets integration step by step
"""

import os
import json
from colorama import init, Fore, Style

init()

def create_google_sheets_setup_guide():
    """Create a comprehensive setup guide for Google Sheets integration"""
    
    print(f"{Fore.CYAN}🚀 Google Sheets Integration Setup Guide{Style.RESET_ALL}")
    print(f"{Fore.CYAN}=" * 60 + Style.RESET_ALL)
    
    guide = f"""
{Fore.YELLOW}📋 STEP 1: Create Google Cloud Project{Style.RESET_ALL}

1. Go to: https://console.cloud.google.com/
2. Click "Create Project" or select an existing project
3. Name your project (e.g., "LinkedIn Job Scraper")

{Fore.YELLOW}📋 STEP 2: Enable Google Sheets API{Style.RESET_ALL}

1. In Google Cloud Console, go to "APIs & Services" → "Library"
2. Search for "Google Sheets API"
3. Click on it and press "Enable"
4. Also enable "Google Drive API" (required for file access)

{Fore.YELLOW}📋 STEP 3: Create Service Account{Style.RESET_ALL}

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "Service Account"
3. Enter name: "linkedin-job-scraper"
4. Grant role: "Editor" 
5. Click "Done"

{Fore.YELLOW}📋 STEP 4: Generate Credentials JSON{Style.RESET_ALL}

1. Find your service account in the list
2. Click on it
3. Go to "Keys" tab
4. Click "Add Key" → "Create new key"
5. Choose "JSON" format
6. Download the file
7. Rename it to "credentials.json"
8. Move it to: {os.getcwd()}

{Fore.YELLOW}📋 STEP 5: Share Google Sheet{Style.RESET_ALL}

Your Google Sheet is already created:
https://docs.google.com/spreadsheets/d/1f-M5QKtH5EqyMJtnmBHLMRuIpUviaEHOXTQgXop7tFk/edit

To share with your service account:
1. Open the Google Sheet
2. Click "Share" button
3. Add the email from credentials.json (client_email field)
4. Give "Editor" permissions

{Fore.YELLOW}📧 EMAIL SETUP (Gmail){Style.RESET_ALL}

1. Enable 2-Factor Authentication on your Gmail account
2. Generate App Password:
   - Google Account → Security → 2-Step Verification → App passwords
   - Select "Mail" and generate password
3. Update .env file with your email and app password

{Fore.GREEN}✅ VERIFICATION{Style.RESET_ALL}

Run this command to test your setup:
python enhanced_main.py --mode test

{Fore.RED}🔒 SECURITY NOTE{Style.RESET_ALL}
- Never commit credentials.json to version control
- Keep your .env file secure
- Use app passwords for Gmail, not your main password
"""
    
    print(guide)
    
    # Check current setup status
    print(f"\n{Fore.BLUE}📊 Current Setup Status:{Style.RESET_ALL}")
    
    credentials_exists = os.path.exists('credentials.json')
    env_exists = os.path.exists('.env')
    
    print(f"{'✅' if credentials_exists else '❌'} credentials.json: {'Found' if credentials_exists else 'Missing'}")
    print(f"{'✅' if env_exists else '❌'} .env file: {'Found' if env_exists else 'Missing'}")
    
    if credentials_exists:
        try:
            with open('credentials.json', 'r') as f:
                creds = json.load(f)
                service_email = creds.get('client_email', 'Unknown')
                print(f"📧 Service Account Email: {service_email}")
                print(f"{Fore.YELLOW}👆 Share your Google Sheet with this email{Style.RESET_ALL}")
        except:
            print(f"{Fore.RED}❌ credentials.json file is corrupted{Style.RESET_ALL}")

def test_setup():
    """Test the Google Sheets setup"""
    print(f"{Fore.CYAN}🧪 Testing Google Sheets Setup...{Style.RESET_ALL}\n")
    
    try:
        from google_sheets_manager import GoogleSheetsManager
        from email_notifier import EmailNotifier
        
        # Test Google Sheets
        sheets_manager = GoogleSheetsManager()
        if sheets_manager.worksheet:
            print(f"{Fore.GREEN}✅ Google Sheets connection successful{Style.RESET_ALL}")
            print(f"📊 Sheet URL: {sheets_manager.get_sheet_url()}")
        else:
            print(f"{Fore.RED}❌ Google Sheets connection failed{Style.RESET_ALL}")
        
        # Test Email
        email_notifier = EmailNotifier()
        if email_notifier.enabled:
            print(f"{Fore.GREEN}✅ Email notifications configured{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}📧 Email notifications disabled{Style.RESET_ALL}")
            
    except Exception as e:
        print(f"{Fore.RED}❌ Setup test failed: {str(e)}{Style.RESET_ALL}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--test':
        test_setup()
    else:
        create_google_sheets_setup_guide()
