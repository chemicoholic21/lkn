#!/usr/bin/env python3
"""
Quick Start Script for LinkedIn GCC Job Scraper
This script helps you get started quickly with different modes
"""

import os
import sys
from colorama import init, Fore, Style
import subprocess

init()

def show_menu():
    """Display the main menu"""
    print(f"""
{Fore.CYAN}🚀 LinkedIn GCC Job Scraper - Quick Start{Style.RESET_ALL}
{Fore.CYAN}{"=" * 50}{Style.RESET_ALL}

{Fore.YELLOW}Choose an option:{Style.RESET_ALL}

{Fore.GREEN}1.{Style.RESET_ALL} 🔍 Single Job Scan (Find jobs now)
{Fore.GREEN}2.{Style.RESET_ALL} 🔄 Continuous Monitoring (Every 30 mins)
{Fore.GREEN}3.{Style.RESET_ALL} 📊 Setup Google Sheets Integration
{Fore.GREEN}4.{Style.RESET_ALL} 🧪 Test Integrations
{Fore.GREEN}5.{Style.RESET_ALL} 📧 Configure Email Notifications
{Fore.GREEN}6.{Style.RESET_ALL} 📋 View Setup Status
{Fore.GREEN}7.{Style.RESET_ALL} 🚪 Exit

{Fore.CYAN}Enter your choice (1-7): {Style.RESET_ALL}""")

def get_python_executable():
    """Get the correct Python executable path"""
    python_path = os.getenv('PYTHON_EXECUTABLE')
    if python_path and os.path.exists(python_path):
        return python_path
    
    # Try to find virtual environment python
    venv_paths = [
        'C:/Users/taniy/OneDrive/Desktop/linkedin_job_scrapper/venv/Scripts/python.exe',
        './venv/Scripts/python.exe',
        './venv/bin/python',
        'python',
        'python3'
    ]
    
    for path in venv_paths:
        if os.path.exists(path):
            return path
    
    return 'python'

def run_single_scan():
    """Run a single job scan"""
    print(f"{Fore.BLUE}🔍 Running single job scan...{Style.RESET_ALL}")
    python_exe = get_python_executable()
    subprocess.run([python_exe, "enhanced_main.py", "--mode", "single"])

def run_continuous_monitoring():
    """Start continuous monitoring"""
    print(f"{Fore.BLUE}🔄 Starting continuous monitoring...{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Press Ctrl+C to stop monitoring{Style.RESET_ALL}")
    python_exe = get_python_executable()
    subprocess.run([python_exe, "enhanced_main.py", "--mode", "monitor"])

def setup_google_sheets():
    """Show Google Sheets setup guide"""
    print(f"{Fore.BLUE}📊 Google Sheets Setup Guide{Style.RESET_ALL}")
    python_exe = get_python_executable()
    subprocess.run([python_exe, "setup_google_sheets.py"])

def test_integrations():
    """Test all integrations"""
    print(f"{Fore.BLUE}🧪 Testing integrations...{Style.RESET_ALL}")
    python_exe = get_python_executable()
    subprocess.run([python_exe, "enhanced_main.py", "--mode", "test"])

def configure_email():
    """Show email configuration guide"""
    print(f"""
{Fore.CYAN}📧 Email Configuration Guide{Style.RESET_ALL}
{Fore.CYAN}{"=" * 40}{Style.RESET_ALL}

{Fore.YELLOW}For Gmail:{Style.RESET_ALL}
1. Enable 2-Factor Authentication
2. Generate App Password:
   - Google Account → Security → App passwords
   - Select "Mail" and generate
3. Update your .env file:

EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
NOTIFICATION_RECIPIENTS=recipient1@gmail.com,recipient2@gmail.com
ENABLE_EMAIL_NOTIFICATIONS=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

{Fore.YELLOW}For Outlook:{Style.RESET_ALL}
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587

{Fore.YELLOW}For Yahoo:{Style.RESET_ALL}
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587

{Fore.GREEN}Then test with: python enhanced_main.py --mode test{Style.RESET_ALL}
    """)

def view_setup_status():
    """Show current setup status"""
    print(f"{Fore.CYAN}📋 Setup Status{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{"=" * 20}{Style.RESET_ALL}")
    
    # Check files
    files_to_check = [
        ('credentials.json', 'Google Sheets credentials'),
        ('.env', 'Environment configuration'),
        ('enhanced_main.py', 'Enhanced main application'),
        ('linkedin_scraper.py', 'LinkedIn scraper'),
        ('google_sheets_manager.py', 'Google Sheets integration'),
        ('email_notifier.py', 'Email notifications')
    ]
    
    for filename, description in files_to_check:
        exists = os.path.exists(filename)
        status = f"{'✅' if exists else '❌'}"
        print(f"{status} {description}: {'Found' if exists else 'Missing'}")
    
    # Check environment variables
    print(f"\n{Fore.YELLOW}Environment Variables:{Style.RESET_ALL}")
    env_vars = [
        'GOOGLE_SHEETS_SPREADSHEET_ID',
        'EMAIL_ADDRESS', 
        'ENABLE_GOOGLE_SHEETS',
        'ENABLE_EMAIL_NOTIFICATIONS'
    ]
    
    for var in env_vars:
        value = os.getenv(var, 'Not Set')
        status = "✅" if value != 'Not Set' else "❌"
        print(f"{status} {var}: {value}")
    
    # Google Sheets specific info
    spreadsheet_id = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
    if spreadsheet_id:
        sheets_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}"
        print(f"\n{Fore.CYAN}📊 Your Google Sheet:{Style.RESET_ALL}")
        print(f"🔗 {sheets_url}")

def main():
    """Main function"""
    while True:
        show_menu()
        choice = input().strip()
        
        if choice == '1':
            run_single_scan()
        elif choice == '2':
            run_continuous_monitoring()
        elif choice == '3':
            setup_google_sheets()
        elif choice == '4':
            test_integrations()
        elif choice == '5':
            configure_email()
        elif choice == '6':
            view_setup_status()
        elif choice == '7':
            print(f"{Fore.GREEN}👋 Goodbye! Happy job hunting!{Style.RESET_ALL}")
            break
        else:
            print(f"{Fore.RED}❌ Invalid choice. Please enter 1-7.{Style.RESET_ALL}")
        
        input(f"\n{Fore.CYAN}Press Enter to continue...{Style.RESET_ALL}")
        os.system('cls' if os.name == 'nt' else 'clear')

if __name__ == "__main__":
    main()
