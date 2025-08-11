# LinkedIn GCC Job Scraper for Bengaluru

An intelligent job scraping system that continuously monitors LinkedIn for the latest tech job opportunities from Global Capability Centers (GCC) in Bengaluru, India.

## 🎯 Features

- **Real-time Monitoring**: Tracks jobs posted within the last 30 minutes
- **GCC Company Verification**: Filters jobs from companies with headquarters outside India
- **Comprehensive Tech Roles**: Covers frontend, backend, full-stack, DevOps, data science, and more
- **Multiple Output Formats**: Table, JSON, and CSV formats
- **Continuous Monitoring**: Automated job discovery with customizable intervals
- **Detailed Job Information**: Extracts skills, experience requirements, and salary info
- **Smart Deduplication**: Removes duplicate job postings
- **Beautiful CLI Interface**: Color-coded output with progress indicators

## 🏢 Target Companies (GCC Examples)

- **USA**: Microsoft, Google, Amazon, Meta, Apple, IBM, Oracle, Cisco, Intel, NVIDIA
- **Germany**: SAP, Siemens, Bosch
- **Netherlands**: Philips, Shell, Unilever
- **Nordic**: Ericsson, Nokia, Spotify
- **Financial**: JPMorgan Chase, Goldman Sachs, Barclays, HSBC
- **Consulting**: Accenture, PwC, EY, KPMG, Deloitte, McKinsey

## 🛠 Installation

1. **Clone or download the project**:
   ```bash
   git clone <repository-url>
   cd linkedin_job_scrapper
   ```

2. **Create and activate virtual environment** (already done):
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment** (optional):
   - Copy `.env` file and update with your credentials
   - Add LinkedIn credentials for enhanced scraping (optional)
   - Add API keys for company verification (optional)

## 🚀 Usage

### Single Search (Default)
```bash
python main.py
```

### Continuous Monitoring
```bash
python main.py --mode monitor --interval 5
```

### Custom Job Age Filter
```bash
python main.py --max-age 15  # Jobs posted in last 15 minutes
```

### Different Output Formats
```bash
python main.py --output json    # JSON format
python main.py --output csv     # CSV format
python main.py --output table   # Table format (default)
```

### Don't Save Results to Files
```bash
python main.py --no-save
```

### Complete Example
```bash
python main.py --mode monitor --max-age 20 --interval 3 --output table
```

## 📊 Output Example

```
🚀 LATEST TECH JOBS FROM GCC COMPANIES IN BENGALURU 🚀
Posted < 30 minutes ago | Scraped at: 2025-08-04 14:30:15
Total Jobs Found: 5
================================================================================

┌─────────────┬─────────────┬─────────────────────┬─────────────┬─────────────┐
│ Company     │ HQ Location │ Job Title           │ Experience  │ Skills      │
├─────────────┼─────────────┼─────────────────────┼─────────────┼─────────────┤
│ Microsoft   │ USA         │ Senior Frontend Dev │ 5-8 years   │ React, TS   │
│ Google      │ USA         │ ML Engineer         │ 3-5 years   │ Python, TF  │
│ Amazon      │ USA         │ DevOps Engineer     │ 4-7 years   │ AWS, K8s    │
│ SAP         │ Germany     │ Full Stack Dev      │ 3-6 years   │ Java, React │
│ Accenture   │ Ireland     │ Data Scientist      │ 2-5 years   │ Python, ML  │
└─────────────┴─────────────┴─────────────────────┴─────────────┴─────────────┘

📊 JOB SEARCH SUMMARY
Total GCC Jobs Found: 5

🏢 COMPANIES WITH OPENINGS:
  Microsoft: 1 job(s)
  Google: 1 job(s)
  Amazon: 1 job(s)
  SAP: 1 job(s)
  Accenture: 1 job(s)

🔥 SUPER FRESH JOBS (posted in minutes):
  • Senior Frontend Developer at Microsoft - 12 mins ago
  • ML Engineer at Google - 18 mins ago
```

## 🎯 Target Tech Roles

- **Frontend**: React, Angular, Vue.js, JavaScript, TypeScript
- **Backend**: Node.js, Python, Java, Go, .NET, Scala
- **Full Stack**: MEAN, MERN, Django, Spring Boot
- **DevOps/SRE**: AWS, Azure, Kubernetes, Docker, Jenkins
- **Data Science**: Python, Machine Learning, TensorFlow, PyTorch
- **Mobile**: iOS, Android, React Native, Flutter
- **Cloud**: AWS, Azure, GCP, Cloud Architecture
- **QA/Testing**: Automation, Selenium, API Testing

## ⚙️ Configuration

### Environment Variables (.env)
```env
# LinkedIn Credentials (Optional)
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password

# API Configuration
APIFY_API_URL=https://api.apify.com/v2/acts/BHzefUZlZRKWxkTck/run-sync-get-dataset-items
APIFY_TOKEN=your_apify_token

# Scraping Settings
MAX_JOB_AGE_MINUTES=30
SCRAPING_INTERVAL_MINUTES=5
MAX_RETRIES=3
```

### Command Line Options
```
--mode {single,monitor}    # single search or continuous monitoring
--max-age INTEGER         # maximum job age in minutes (default: 30)
--interval INTEGER        # monitoring interval in minutes (default: 5)
--output {table,json,csv} # output format (default: table)
--no-save                # do not save results to files
```

## 📁 Output Files

The scraper automatically saves results in multiple formats:
- `gcc_jobs_YYYYMMDD_HHMMSS.json` - JSON format with full data
- `gcc_jobs_YYYYMMDD_HHMMSS.csv` - CSV format for spreadsheet analysis
- `gcc_jobs_YYYYMMDD_HHMMSS.txt` - Formatted table for reports

## 🔍 How It Works

1. **Job Discovery**: Searches LinkedIn with targeted keywords for tech roles
2. **Location Filtering**: Filters jobs specifically in Bengaluru, Karnataka
3. **Freshness Check**: Only includes jobs posted within specified time window
4. **GCC Verification**: Checks if companies are Global Capability Centers
5. **Detail Extraction**: Fetches comprehensive job information
6. **Smart Formatting**: Presents results in user-friendly formats
7. **Continuous Monitoring**: Optionally runs on schedule for real-time updates

## 🚨 Rate Limiting & Ethics

- Built-in delays between requests to respect LinkedIn's servers
- Random user agents to avoid detection
- Configurable retry mechanisms
- Respects robots.txt and rate limits
- For educational and job search purposes only

## 🛡️ Error Handling

- Graceful handling of network timeouts
- Automatic retry mechanisms
- Detailed logging for debugging
- Fallback parsing methods for different LinkedIn layouts

## 📈 Monitoring Features

- Real-time job alerts for super fresh postings
- Duplicate detection across search sessions
- Company-wise job distribution analysis
- Historical job tracking (when running continuously)

## 💡 Tips for Best Results

1. **Run during business hours** (9 AM - 6 PM IST) for maximum job postings
2. **Use continuous monitoring** during peak hiring seasons
3. **Set max-age to 15-20 minutes** for truly fresh opportunities
4. **Monitor multiple times per day** for comprehensive coverage
5. **Save results regularly** for trend analysis

## 🐛 Troubleshooting

### Common Issues:
1. **No jobs found**: LinkedIn may have changed their layout, check logs
2. **Rate limiting**: Increase delays between requests
3. **Company not recognized**: Add to GCC_COMPANIES in config.py
4. **Connection errors**: Check internet connection and proxy settings

### Debug Mode:
```bash
# Enable verbose logging
export PYTHONPATH=.
python -c "import logging; logging.basicConfig(level=logging.DEBUG)"
python main.py
```

## 🔧 Customization

### Add New GCC Companies
Edit `config.py` and add to `GCC_COMPANIES` dictionary:
```python
"your_company": {"hq": "Country", "name": "Company Name"}
```

### Modify Search Keywords
Update `TECH_ROLES` list in `config.py` with additional role keywords.

### Change Output Format
Modify `output_formatter.py` to customize table layouts and styling.

## 📞 Support

For issues or feature requests:
1. Check the logs in `gcc_job_scraper.log`
2. Verify your internet connection
3. Ensure all dependencies are installed
4. Check if LinkedIn has updated their website structure

## ⚖️ Legal Disclaimer

This tool is for educational and personal job search purposes only. Users are responsible for:
- Complying with LinkedIn's Terms of Service
- Respecting website rate limits
- Using scraped data responsibly
- Not violating any applicable laws or regulations

## 🎉 Happy Job Hunting!

Find your dream tech job at a Global Capability Center in Bengaluru! 🚀
