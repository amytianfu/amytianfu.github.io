# Research Report & Transcript Downloader and Summarizer

A Python tool that automates downloading research reports from **CapitalIQ** and customer call transcripts from **Tegus**, then uses AI to summarize them for new developments and key insights.

## Features

- 🔍 **Automated Downloads**: Fetch research reports and transcripts via API
- 🤖 **AI-Powered Summarization**: Extract key developments using GPT-4
- 📊 **Multiple Output Formats**: Save summaries as JSON, CSV, or both
- 🎯 **Smart Filtering**: Focus on specific companies, tickers, and date ranges
- 📝 **Detailed Logging**: Track all operations with comprehensive logs
- ⚙️ **Flexible Configuration**: Easy setup via config files or environment variables

## Table of Contents

- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Requirements](#api-requirements)
- [Output Structure](#output-structure)
- [Examples](#examples)
- [Troubleshooting](#troubleshooting)

## Installation

### Prerequisites

- Python 3.8 or higher
- API access to CapitalIQ and/or Tegus
- OpenAI API key (for AI summarization)

### Step 1: Clone or Navigate to the Tool

```bash
cd tools/research-downloader
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### Option 1: Using Environment Variables (Recommended)

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your credentials:
   ```bash
   nano .env  # or use your preferred editor
   ```

3. Fill in your API keys:
   ```env
   CAPITALIQ_API_KEY=your_actual_api_key_here
   CAPITALIQ_USERNAME=your_username
   CAPITALIQ_PASSWORD=your_password
   TEGUS_API_KEY=your_tegus_api_key
   OPENAI_API_KEY=sk-your_openai_key_here
   ```

### Option 2: Using Configuration File

1. Copy the template configuration:
   ```bash
   cp config.template.json config.json
   ```

2. Edit `config.json` with your credentials:
   ```bash
   nano config.json
   ```

3. Update all fields marked with `YOUR_*`:
   ```json
   {
     "capitaliq": {
       "api_key": "your_actual_api_key",
       "username": "your_username",
       "password": "your_password"
     },
     "tegus": {
       "api_key": "your_tegus_key"
     },
     "openai": {
       "api_key": "sk-your_openai_key"
     }
   }
   ```

## API Requirements

### CapitalIQ

**Required Access:**
- CapitalIQ Pro or higher subscription
- API credentials from S&P Global Market Intelligence
- Access to Research Reports API

**How to Get Credentials:**
1. Contact your S&P Global Market Intelligence representative
2. Request API access for your CapitalIQ subscription
3. Obtain: API Key, Username, and Password

**Documentation:** https://www.spglobal.com/marketintelligence/en/client-segments/capital-iq

### Tegus

**Required Access:**
- Tegus platform subscription
- API key from your Tegus account

**How to Get API Key:**
1. Log in to Tegus platform
2. Navigate to Settings → API Access
3. Generate new API key

**Documentation:** https://www.tegus.com/

### OpenAI

**Required:**
- OpenAI API account
- API key with GPT-4 access

**How to Get API Key:**
1. Sign up at https://platform.openai.com/
2. Go to API Keys section
3. Create new secret key

**Cost Estimate:** ~$0.03-0.10 per document summary

## Usage

### Basic Commands

#### Download and Summarize CapitalIQ Reports

```bash
python research_summarizer.py --source capitaliq --ticker AAPL --days 30
```

#### Download and Summarize Tegus Transcripts

```bash
python research_summarizer.py --source tegus --company "Apple Inc" --days 30
```

#### Process Both Sources

```bash
python research_summarizer.py --source both --ticker AAPL --company "Apple Inc" --days 60
```

### Command-Line Arguments

| Argument | Description | Required | Default |
|----------|-------------|----------|---------|
| `--source` | Data source: `capitaliq`, `tegus`, or `both` | No | `both` |
| `--ticker` | Stock ticker symbol (e.g., AAPL, MSFT) | Yes for CapitalIQ | - |
| `--company` | Company name for Tegus | Yes for Tegus | - |
| `--days` | Number of days to look back | No | `30` |
| `--config` | Path to config file | No | `config.json` |

## Output Structure

The tool creates the following directory structure:

```
output/
├── reports/              # Downloaded CapitalIQ research reports
│   ├── report_123.pdf
│   └── report_456.pdf
├── transcripts/          # Downloaded Tegus transcripts
│   ├── transcript_789_2024-01-15.txt
│   └── transcript_101_2024-01-20.txt
└── summaries/            # AI-generated summaries
    ├── summaries_20240125_143022.json
    └── summaries_20240125_143022.csv
```

### Summary Output Format

#### JSON Format
```json
[
  {
    "summary": "KEY DEVELOPMENTS:\n1. ...\n2. ...",
    "source": "CapitalIQ",
    "ticker": "AAPL",
    "doc_type": "report",
    "timestamp": "2024-01-25T14:30:22",
    "model": "gpt-4-turbo-preview",
    "file_path": "./output/reports/report_123.pdf",
    "metadata": {...}
  }
]
```

#### CSV Format
| timestamp | source | company | doc_type | summary | file_path |
|-----------|--------|---------|----------|---------|-----------|
| 2024-01-25T14:30:22 | CapitalIQ | AAPL | report | KEY DEVELOPMENTS: 1. ... | ./output/reports/... |

## Examples

### Example 1: Technology Sector Analysis

Download and analyze reports for major tech companies:

```bash
# Apple
python research_summarizer.py --source both --ticker AAPL --company "Apple Inc" --days 90

# Microsoft
python research_summarizer.py --source both --ticker MSFT --company "Microsoft" --days 90

# Google
python research_summarizer.py --source both --ticker GOOGL --company "Alphabet Inc" --days 90
```

### Example 2: Recent Updates Only

Get just the last 7 days of updates:

```bash
python research_summarizer.py --source capitaliq --ticker TSLA --days 7
```

### Example 3: Comprehensive Historical Analysis

Analyze 6 months of data:

```bash
python research_summarizer.py --source both --ticker NVDA --company "NVIDIA" --days 180
```

### Example 4: Custom Configuration

Use a custom config file for different credentials:

```bash
python research_summarizer.py --source tegus --company "Tesla" --config ./configs/prod_config.json
```

## Advanced Configuration

### Customizing Summarization Focus

Edit `config.json` to customize what the AI focuses on:

```json
{
  "summarization": {
    "max_length": 500,
    "focus_areas": [
      "revenue and earnings",
      "product announcements",
      "market share changes",
      "regulatory risks",
      "competitive threats",
      "management changes"
    ]
  }
}
```

### Changing Output Format

```json
{
  "output": {
    "directory": "./my_output_folder",
    "format": "csv"  // Options: "json", "csv", "both"
  }
}
```

### Using Different AI Models

```json
{
  "openai": {
    "api_key": "sk-...",
    "model": "gpt-3.5-turbo"  // Cheaper alternative to gpt-4
  }
}
```

## Troubleshooting

### Issue: "Authentication Failed"

**Solution:**
- Verify your API credentials in `.env` or `config.json`
- Check if your subscription includes API access
- Ensure no extra spaces in API keys

### Issue: "No reports found"

**Solution:**
- Try expanding the `--days` parameter
- Verify the ticker symbol is correct
- Check if your subscription includes access to reports for this company

### Issue: "OpenAI API Error"

**Solution:**
- Verify your OpenAI API key is valid
- Check your OpenAI account has sufficient credits
- Try using `gpt-3.5-turbo` instead of `gpt-4` (cheaper)

### Issue: "PDF parsing errors"

**Solution:**
- Install additional dependencies:
  ```bash
  pip install pdfplumber pypdf2 --upgrade
  ```
- Some encrypted PDFs may not be parsable

### Issue: Import errors

**Solution:**
```bash
# Reinstall all dependencies
pip install --upgrade -r requirements.txt

# If still issues, try:
pip install --upgrade pip
pip install --force-reinstall -r requirements.txt
```

## Logging

All operations are logged to `research_summarizer.log`. Check this file for detailed information about:
- API authentication attempts
- Download progress
- Summarization results
- Errors and warnings

View logs in real-time:
```bash
tail -f research_summarizer.log
```

## Security Best Practices

1. **Never commit credentials to git**
   - `.env` and `config.json` are in `.gitignore`
   - Always use the template files for sharing

2. **Protect your API keys**
   - Use environment variables in production
   - Rotate keys periodically
   - Set up IP restrictions where possible

3. **Secure your output**
   - Downloaded reports may contain sensitive information
   - Store output directory in a secure location
   - Consider encrypting output files

## Performance Tips

1. **Batch processing**: Process multiple companies in a script
2. **Parallel downloads**: Modify code to download concurrently
3. **Caching**: Downloaded reports are saved locally to avoid re-downloads
4. **Use cheaper AI models**: `gpt-3.5-turbo` is 10x cheaper than `gpt-4`

## License

This tool is for authorized use only. Ensure you comply with:
- CapitalIQ Terms of Service
- Tegus Terms of Service
- OpenAI Usage Policies

## Support

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review logs in `research_summarizer.log`
3. Contact your API provider for authentication issues

## Roadmap

Planned features:
- [ ] Support for Bloomberg Terminal API
- [ ] Email notifications for new reports
- [ ] Automated scheduling (daily/weekly runs)
- [ ] Web dashboard for viewing summaries
- [ ] Excel export with formatting
- [ ] Comparison analysis across time periods

## Contributing

Contributions welcome! Please:
1. Test your changes thoroughly
2. Update documentation
3. Follow existing code style

---

**Version:** 1.0.0
**Last Updated:** January 2025
