#!/usr/bin/env python3
"""
Research Report & Transcript Downloader and Summarizer

This tool downloads research reports from CapitalIQ and customer call transcripts
from Tegus, then summarizes them for new developments and key insights.

Usage:
    python research_summarizer.py --source capitaliq --ticker AAPL
    python research_summarizer.py --source tegus --company "Apple Inc"
    python research_summarizer.py --config config.json
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
import logging

# Third-party imports (install via requirements.txt)
try:
    import requests
    from requests.auth import HTTPBasicAuth
    import openai
    from bs4 import BeautifulSoup
    import pandas as pd
except ImportError as e:
    print(f"Error: Missing required package. Please run: pip install -r requirements.txt")
    print(f"Details: {e}")
    sys.exit(1)


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('research_summarizer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Config:
    """Configuration manager for API credentials and settings."""

    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict:
        """Load configuration from JSON file."""
        if not os.path.exists(self.config_path):
            logger.warning(f"Config file not found: {self.config_path}")
            return self._get_default_config()

        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in config file: {e}")
            return self._get_default_config()

    def _get_default_config(self) -> Dict:
        """Return default configuration structure."""
        return {
            "capitaliq": {
                "api_key": os.getenv("CAPITALIQ_API_KEY", ""),
                "username": os.getenv("CAPITALIQ_USERNAME", ""),
                "password": os.getenv("CAPITALIQ_PASSWORD", ""),
                "base_url": "https://api-ciq.marketintelligence.spglobal.com"
            },
            "tegus": {
                "api_key": os.getenv("TEGUS_API_KEY", ""),
                "base_url": "https://api.tegus.com"
            },
            "openai": {
                "api_key": os.getenv("OPENAI_API_KEY", ""),
                "model": "gpt-4-turbo-preview"
            },
            "output": {
                "directory": "./output",
                "format": "both"  # Options: json, csv, both
            },
            "summarization": {
                "max_length": 500,
                "focus_areas": [
                    "financial performance",
                    "strategic initiatives",
                    "market trends",
                    "competitive landscape",
                    "regulatory changes"
                ]
            }
        }

    def get(self, key: str, default=None):
        """Get configuration value by key."""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        return value


class CapitalIQClient:
    """Client for downloading research reports from CapitalIQ."""

    def __init__(self, config: Config):
        self.config = config
        self.base_url = config.get("capitaliq.base_url")
        self.api_key = config.get("capitaliq.api_key")
        self.username = config.get("capitaliq.username")
        self.password = config.get("capitaliq.password")
        self.session = requests.Session()

        if not self.api_key:
            logger.warning("CapitalIQ API key not configured")

    def authenticate(self) -> bool:
        """Authenticate with CapitalIQ API."""
        if not self.api_key:
            logger.error("CapitalIQ API key is required")
            return False

        try:
            # CapitalIQ typically uses OAuth2 or API key authentication
            # This is a placeholder - adjust based on actual API requirements
            auth_url = f"{self.base_url}/oauth/token"
            headers = {"Content-Type": "application/x-www-form-urlencoded"}
            data = {
                "grant_type": "client_credentials",
                "client_id": self.username,
                "client_secret": self.password
            }

            response = self.session.post(auth_url, headers=headers, data=data)

            if response.status_code == 200:
                token_data = response.json()
                self.session.headers.update({
                    "Authorization": f"Bearer {token_data.get('access_token')}"
                })
                logger.info("Successfully authenticated with CapitalIQ")
                return True
            else:
                logger.error(f"Authentication failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False

    def search_reports(self, ticker: str, days_back: int = 30) -> List[Dict]:
        """
        Search for research reports by ticker symbol.

        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL')
            days_back: Number of days to look back for reports

        Returns:
            List of report metadata dictionaries
        """
        try:
            # Placeholder API endpoint - adjust based on actual CapitalIQ API
            search_url = f"{self.base_url}/v1/research/search"

            start_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")

            params = {
                "ticker": ticker,
                "startDate": start_date,
                "documentType": "research_report",
                "limit": 50
            }

            response = self.session.get(search_url, params=params)

            if response.status_code == 200:
                reports = response.json().get('data', [])
                logger.info(f"Found {len(reports)} reports for {ticker}")
                return reports
            else:
                logger.error(f"Search failed: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Error searching reports: {e}")
            return []

    def download_report(self, report_id: str, output_dir: str) -> Optional[str]:
        """
        Download a specific report by ID.

        Args:
            report_id: Unique identifier for the report
            output_dir: Directory to save the report

        Returns:
            Path to downloaded file or None if failed
        """
        try:
            download_url = f"{self.base_url}/v1/research/document/{report_id}"

            response = self.session.get(download_url, stream=True)

            if response.status_code == 200:
                # Extract filename from headers or use report_id
                filename = response.headers.get('Content-Disposition', f'{report_id}.pdf')
                if 'filename=' in filename:
                    filename = filename.split('filename=')[-1].strip('"')

                filepath = os.path.join(output_dir, filename)

                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)

                logger.info(f"Downloaded report: {filepath}")
                return filepath
            else:
                logger.error(f"Download failed: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error downloading report: {e}")
            return None


class TegusClient:
    """Client for downloading customer call transcripts from Tegus."""

    def __init__(self, config: Config):
        self.config = config
        self.base_url = config.get("tegus.base_url")
        self.api_key = config.get("tegus.api_key")
        self.session = requests.Session()

        if not self.api_key:
            logger.warning("Tegus API key not configured")

    def authenticate(self) -> bool:
        """Authenticate with Tegus API."""
        if not self.api_key:
            logger.error("Tegus API key is required")
            return False

        try:
            # Tegus typically uses API key in headers
            self.session.headers.update({
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            })

            # Test the connection
            test_url = f"{self.base_url}/v1/companies"
            response = self.session.get(test_url, params={"limit": 1})

            if response.status_code == 200:
                logger.info("Successfully authenticated with Tegus")
                return True
            else:
                logger.error(f"Authentication failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False

    def search_transcripts(self, company_name: str, days_back: int = 30) -> List[Dict]:
        """
        Search for customer call transcripts by company name.

        Args:
            company_name: Name of the company
            days_back: Number of days to look back for transcripts

        Returns:
            List of transcript metadata dictionaries
        """
        try:
            search_url = f"{self.base_url}/v1/transcripts/search"

            start_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")

            params = {
                "company": company_name,
                "startDate": start_date,
                "limit": 50
            }

            response = self.session.get(search_url, params=params)

            if response.status_code == 200:
                transcripts = response.json().get('data', [])
                logger.info(f"Found {len(transcripts)} transcripts for {company_name}")
                return transcripts
            else:
                logger.error(f"Search failed: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Error searching transcripts: {e}")
            return []

    def download_transcript(self, transcript_id: str, output_dir: str) -> Optional[str]:
        """
        Download a specific transcript by ID.

        Args:
            transcript_id: Unique identifier for the transcript
            output_dir: Directory to save the transcript

        Returns:
            Path to downloaded file or None if failed
        """
        try:
            download_url = f"{self.base_url}/v1/transcripts/{transcript_id}"

            response = self.session.get(download_url)

            if response.status_code == 200:
                data = response.json()
                filename = f"{transcript_id}_{data.get('date', 'unknown')}.txt"
                filepath = os.path.join(output_dir, filename)

                # Extract transcript text
                transcript_text = data.get('transcript', data.get('content', ''))

                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(transcript_text)

                logger.info(f"Downloaded transcript: {filepath}")
                return filepath
            else:
                logger.error(f"Download failed: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error downloading transcript: {e}")
            return None


class Summarizer:
    """Summarize research reports and transcripts using AI."""

    def __init__(self, config: Config):
        self.config = config
        self.api_key = config.get("openai.api_key")
        self.model = config.get("openai.model", "gpt-4-turbo-preview")

        if self.api_key:
            openai.api_key = self.api_key
        else:
            logger.warning("OpenAI API key not configured")

    def summarize_document(self, content: str, doc_type: str = "report") -> Dict:
        """
        Summarize a document using AI.

        Args:
            content: Text content of the document
            doc_type: Type of document ('report' or 'transcript')

        Returns:
            Dictionary with summary and extracted insights
        """
        if not self.api_key:
            logger.warning("OpenAI API key not set, using basic summarization")
            return self._basic_summarization(content, doc_type)

        try:
            focus_areas = self.config.get("summarization.focus_areas", [])
            focus_text = ", ".join(focus_areas)

            prompt = f"""
            Analyze the following {doc_type} and provide a concise summary focusing on:
            {focus_text}

            Extract only NEW DEVELOPMENTS and IMPORTANT INSIGHTS. Structure your response as:

            1. KEY DEVELOPMENTS: List 3-5 most important new developments
            2. FINANCIAL HIGHLIGHTS: Any significant financial data or changes
            3. STRATEGIC INITIATIVES: New strategies or business changes
            4. MARKET INSIGHTS: Relevant market trends or competitive dynamics
            5. ACTIONABLE ITEMS: What investors/analysts should pay attention to

            Document content:
            {content[:8000]}  # Limit to avoid token limits
            """

            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a financial analyst expert at summarizing research reports and call transcripts."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )

            summary = response.choices[0].message.content

            return {
                "summary": summary,
                "model": self.model,
                "timestamp": datetime.now().isoformat(),
                "doc_type": doc_type,
                "success": True
            }
        except Exception as e:
            logger.error(f"Error in AI summarization: {e}")
            return self._basic_summarization(content, doc_type)

    def _basic_summarization(self, content: str, doc_type: str) -> Dict:
        """
        Fallback basic summarization without AI.

        Args:
            content: Text content
            doc_type: Type of document

        Returns:
            Dictionary with basic summary
        """
        # Simple extractive summarization
        sentences = content.split('.')

        # Take first few sentences and sentences with key financial terms
        key_terms = ['revenue', 'earnings', 'growth', 'profit', 'margin',
                     'guidance', 'outlook', 'announced', 'launched']

        important_sentences = []
        for sentence in sentences[:5]:
            important_sentences.append(sentence.strip())

        for sentence in sentences:
            if any(term.lower() in sentence.lower() for term in key_terms):
                if sentence not in important_sentences:
                    important_sentences.append(sentence.strip())
                    if len(important_sentences) >= 10:
                        break

        summary = '. '.join(important_sentences)

        return {
            "summary": summary,
            "model": "basic_extraction",
            "timestamp": datetime.now().isoformat(),
            "doc_type": doc_type,
            "success": True,
            "note": "Basic summarization used (OpenAI API not configured)"
        }


class ResearchSummarizer:
    """Main orchestrator for downloading and summarizing research documents."""

    def __init__(self, config_path: str = "config.json"):
        self.config = Config(config_path)
        self.capitaliq = CapitalIQClient(self.config)
        self.tegus = TegusClient(self.config)
        self.summarizer = Summarizer(self.config)
        self.output_dir = self.config.get("output.directory", "./output")

        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "reports"), exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "transcripts"), exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "summaries"), exist_ok=True)

    def process_capitaliq_reports(self, ticker: str, days_back: int = 30) -> List[Dict]:
        """
        Download and summarize CapitalIQ research reports.

        Args:
            ticker: Stock ticker symbol
            days_back: Number of days to look back

        Returns:
            List of summaries
        """
        logger.info(f"Processing CapitalIQ reports for {ticker}")

        if not self.capitaliq.authenticate():
            logger.error("Failed to authenticate with CapitalIQ")
            return []

        reports = self.capitaliq.search_reports(ticker, days_back)
        summaries = []

        for report in reports:
            report_id = report.get('id')
            logger.info(f"Processing report: {report_id}")

            # Download report
            reports_dir = os.path.join(self.output_dir, "reports")
            filepath = self.capitaliq.download_report(report_id, reports_dir)

            if filepath:
                # Extract text (for PDFs, you'd need PyPDF2 or similar)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()

                    # Summarize
                    summary = self.summarizer.summarize_document(content, "report")
                    summary['source'] = 'CapitalIQ'
                    summary['ticker'] = ticker
                    summary['report_id'] = report_id
                    summary['file_path'] = filepath
                    summary['metadata'] = report

                    summaries.append(summary)
                except Exception as e:
                    logger.error(f"Error processing report {report_id}: {e}")

        return summaries

    def process_tegus_transcripts(self, company: str, days_back: int = 30) -> List[Dict]:
        """
        Download and summarize Tegus transcripts.

        Args:
            company: Company name
            days_back: Number of days to look back

        Returns:
            List of summaries
        """
        logger.info(f"Processing Tegus transcripts for {company}")

        if not self.tegus.authenticate():
            logger.error("Failed to authenticate with Tegus")
            return []

        transcripts = self.tegus.search_transcripts(company, days_back)
        summaries = []

        for transcript in transcripts:
            transcript_id = transcript.get('id')
            logger.info(f"Processing transcript: {transcript_id}")

            # Download transcript
            transcripts_dir = os.path.join(self.output_dir, "transcripts")
            filepath = self.tegus.download_transcript(transcript_id, transcripts_dir)

            if filepath:
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()

                    # Summarize
                    summary = self.summarizer.summarize_document(content, "transcript")
                    summary['source'] = 'Tegus'
                    summary['company'] = company
                    summary['transcript_id'] = transcript_id
                    summary['file_path'] = filepath
                    summary['metadata'] = transcript

                    summaries.append(summary)
                except Exception as e:
                    logger.error(f"Error processing transcript {transcript_id}: {e}")

        return summaries

    def save_summaries(self, summaries: List[Dict]) -> None:
        """
        Save summaries to files.

        Args:
            summaries: List of summary dictionaries
        """
        if not summaries:
            logger.warning("No summaries to save")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_format = self.config.get("output.format", "both")

        # Save as JSON
        if output_format in ["json", "both"]:
            json_path = os.path.join(
                self.output_dir,
                "summaries",
                f"summaries_{timestamp}.json"
            )
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(summaries, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved JSON summaries to: {json_path}")

        # Save as CSV
        if output_format in ["csv", "both"]:
            csv_path = os.path.join(
                self.output_dir,
                "summaries",
                f"summaries_{timestamp}.csv"
            )

            # Flatten the data for CSV
            flattened = []
            for s in summaries:
                flat = {
                    'timestamp': s.get('timestamp'),
                    'source': s.get('source'),
                    'company': s.get('company', s.get('ticker', 'N/A')),
                    'doc_type': s.get('doc_type'),
                    'summary': s.get('summary'),
                    'file_path': s.get('file_path')
                }
                flattened.append(flat)

            df = pd.DataFrame(flattened)
            df.to_csv(csv_path, index=False, encoding='utf-8')
            logger.info(f"Saved CSV summaries to: {csv_path}")


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Download and summarize research reports and transcripts"
    )
    parser.add_argument(
        "--source",
        choices=["capitaliq", "tegus", "both"],
        default="both",
        help="Data source to use"
    )
    parser.add_argument(
        "--ticker",
        help="Stock ticker symbol (for CapitalIQ)"
    )
    parser.add_argument(
        "--company",
        help="Company name (for Tegus)"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="Number of days to look back (default: 30)"
    )
    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to configuration file (default: config.json)"
    )

    args = parser.parse_args()

    # Validation
    if args.source in ["capitaliq", "both"] and not args.ticker:
        parser.error("--ticker is required when using CapitalIQ")

    if args.source in ["tegus", "both"] and not args.company:
        parser.error("--company is required when using Tegus")

    # Initialize summarizer
    summarizer = ResearchSummarizer(args.config)

    all_summaries = []

    # Process CapitalIQ reports
    if args.source in ["capitaliq", "both"]:
        logger.info("=" * 60)
        logger.info("Processing CapitalIQ Research Reports")
        logger.info("=" * 60)
        ciq_summaries = summarizer.process_capitaliq_reports(args.ticker, args.days)
        all_summaries.extend(ciq_summaries)

    # Process Tegus transcripts
    if args.source in ["tegus", "both"]:
        logger.info("=" * 60)
        logger.info("Processing Tegus Customer Call Transcripts")
        logger.info("=" * 60)
        tegus_summaries = summarizer.process_tegus_transcripts(args.company, args.days)
        all_summaries.extend(tegus_summaries)

    # Save results
    summarizer.save_summaries(all_summaries)

    # Print summary
    logger.info("=" * 60)
    logger.info("PROCESSING COMPLETE")
    logger.info("=" * 60)
    logger.info(f"Total documents processed: {len(all_summaries)}")
    logger.info(f"Output directory: {summarizer.output_dir}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
