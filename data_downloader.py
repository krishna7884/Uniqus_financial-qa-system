"""
SEC EDGAR 10-K Filing Downloader
Downloads 10-K filings for Google, Microsoft, and NVIDIA from specified years
"""

import requests
import os
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
from tqdm import tqdm
from config import COMPANY_CIKS, YEARS, SEC_BASE_URL

class SECFilingDownloader:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Financial Q&A System (contact@example.com)',
            'Accept-Encoding': 'gzip, deflate',
            'Host': 'www.sec.gov'
        })
        
        # Create data directory
        os.makedirs(data_dir, exist_ok=True)
        
    def get_filing_urls(self, cik, year):
        """Get 10-K filing URLs for a company and year"""
        url = f"{SEC_BASE_URL}/cgi-bin/browse-edgar"
        params = {
            'CIK': cik,
            'type': '10-K',
            'dateb': f'{year}1231',
            'datea': f'{year}0101',
            'owner': 'exclude',
            'count': '100'
        }
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            filing_urls = []
            # Find filing links in the results table
            for row in soup.find_all('tr'):
                cells = row.find_all('td')
                if len(cells) >= 4:
                    filing_date = cells[3].get_text().strip()
                    if str(year) in filing_date:
                        link = cells[1].find('a')
                        if link:
                            filing_urls.append(urljoin(SEC_BASE_URL, link['href']))
            
            return filing_urls[:1]  # Return only the first (most recent) filing for the year
            
        except Exception as e:
            print(f"Error getting filing URLs for CIK {cik}, year {year}: {e}")
            return []
    
    def get_document_urls(self, filing_url):
        """Get document URLs from a filing page"""
        try:
            response = self.session.get(filing_url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            doc_urls = []
            # Look for 10-K document links
            for link in soup.find_all('a'):
                href = link.get('href', '')
                text = link.get_text().strip()
                
                # Look for 10-K document links
                if ('10-K' in text or '10k' in text.lower()) and href.endswith('.txt'):
                    doc_urls.append(urljoin(SEC_BASE_URL, href))
            
            return doc_urls
            
        except Exception as e:
            print(f"Error getting document URLs from {filing_url}: {e}")
            return []
    
    def download_filing(self, doc_url, company, year):
        """Download a 10-K filing document"""
        try:
            response = self.session.get(doc_url)
            response.raise_for_status()
            
            # Create filename
            filename = f"{company}_{year}_10K.txt"
            filepath = os.path.join(self.data_dir, filename)
            
            # Save the document
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            print(f"Downloaded: {filename}")
            return filepath
            
        except Exception as e:
            print(f"Error downloading {doc_url}: {e}")
            return None
    
    def download_all_filings(self):
        """Download all 10-K filings for all companies and years"""
        print("Starting SEC filing download...")
        
        for company, cik in COMPANY_CIKS.items():
            print(f"\nProcessing {company} (CIK: {cik})")
            
            for year in YEARS:
                print(f"  Year {year}:")
                
                # Get filing URLs
                filing_urls = self.get_filing_urls(cik, year)
                
                if not filing_urls:
                    print(f"    No 10-K filings found for {year}")
                    continue
                
                # Get document URLs from the first filing
                doc_urls = self.get_document_urls(filing_urls[0])
                
                if not doc_urls:
                    print(f"    No 10-K documents found in filing")
                    continue
                
                # Download the first 10-K document
                filepath = self.download_filing(doc_urls[0], company, year)
                
                if filepath:
                    print(f"    ✓ Downloaded {company} {year} 10-K")
                else:
                    print(f"    ✗ Failed to download {company} {year} 10-K")
                
                # Be respectful to SEC servers
                time.sleep(1)
        
        print("\nDownload complete!")

def main():
    downloader = SECFilingDownloader()
    downloader.download_all_filings()

if __name__ == "__main__":
    main()