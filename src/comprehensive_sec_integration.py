"""
Comprehensive SEC Filing Integration for AlphaSec Newsletter
Supports all major SEC form types and real-time data pulling
"""

import requests
import json
from datetime import datetime, timedelta
import time
from typing import Dict, List, Optional, Any

class ComprehensiveSECClient:
    """
    Complete SEC EDGAR API client supporting all major form types
    """
    
    def __init__(self, user_email: str = "liayatou@gmail.com"):
        self.base_url = "https://data.sec.gov"
        self.company_tickers_url = "https://www.sec.gov/files/company_tickers.json"
        self.headers = {
            'User-Agent': user_email,
            'Accept-Encoding': 'gzip, deflate',
            'Host': 'www.sec.gov'
        }
        
        # All supported SEC form types organized by category
        self.form_types = {
            'periodic_reports': {
                '10-K': 'Annual report (comprehensive financial performance, audited statements)',
                '10-Q': 'Quarterly report (unaudited financials)',
                '8-K': 'Current report (material events: mergers, earnings, leadership changes, bankruptcies)',
                '20-F': 'Annual report for foreign private issuers (similar to 10-K)',
                '40-F': 'Annual report for Canadian issuers using MJDS',
                '6-K': 'Current reports for foreign issuers'
            },
            'registration_statements': {
                'S-1': 'Initial registration (often IPO)',
                'S-3': 'Simplified registration for seasoned issuers',
                'S-4': 'Securities issued in mergers, acquisitions, or exchange offers',
                'S-8': 'Securities for employee benefit plans',
                'F-1': 'Initial registration for foreign issuers',
                'F-3': 'Simplified registration for foreign issuers',
                'F-4': 'Securities for foreign issuers in mergers/acquisitions',
                'F-6': 'Depositary shares for foreign issuers'
            },
            'beneficial_ownership': {
                '13D': 'Filed by anyone who acquires >5% of a company (active investors)',
                '13G': 'Similar to 13D, but for passive investors',
                '13F': 'Quarterly holdings of institutional investment managers (>$100M AUM)'
            },
            'insider_trading': {
                '3': 'Initial statement of ownership by insiders',
                '4': 'Report of insider changes in ownership (buys/sells)',
                '5': 'Annual summary of insider transactions not previously reported'
            },
            'proxy_materials': {
                'DEF 14A': 'Definitive proxy statement (shareholder votes, board elections, mergers)',
                'PRE 14A': 'Preliminary proxy statement',
                '14C': 'Information statement (no shareholder vote solicited)'
            },
            'investment_companies': {
                'N-CSR': 'Certified shareholder report',
                'N-Q': 'Portfolio holdings reports (legacy)',
                'N-PORT': 'Portfolio holdings reports (current)',
                'N-MFP': 'Money market fund portfolio report',
                'N-1A': 'Registration for open-end mutual funds',
                'N-2': 'Registration for closed-end funds'
            },
            'other_forms': {
                '11-K': 'Annual report of employee stock purchase, savings plans',
                'SD': 'Specialized disclosure (conflict minerals)',
                '144': 'Notice of proposed sale of restricted securities',
                '425': 'Prospectus filings related to business combinations',
                'S-11': 'Real estate investment trust (REIT) securities registration',
                'ABS-15G': 'Asset-backed securities reports',
                'D': 'Private offering notice under Regulation D'
            }
        }
        
        # Cache for company data
        self._company_cache = {}
        self._last_cache_update = None
    
    def get_all_companies(self) -> Dict[str, Any]:
        """
        Get complete company ticker/CIK mapping from SEC
        """
        try:
            # Update cache if older than 1 hour
            if (not self._company_cache or 
                not self._last_cache_update or 
                datetime.now() - self._last_cache_update > timedelta(hours=1)):
                
                response = requests.get(self.company_tickers_url, headers=self.headers)
                response.raise_for_status()
                
                self._company_cache = response.json()
                self._last_cache_update = datetime.now()
                
            return self._company_cache
            
        except Exception as e:
            print(f"Error fetching company data: {e}")
            return {}
    
    def search_companies(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Search companies by ticker or name
        """
        companies = self.get_all_companies()
        results = []
        query_lower = query.lower()
        
        # The company tickers JSON has numeric keys, not CIK keys
        for key, company_data in companies.items():
            if isinstance(company_data, dict):
                ticker = company_data.get('ticker', '').lower()
                title = company_data.get('title', '').lower()
                
                if query_lower in ticker or query_lower in title:
                    # Use cik_str from the data, not the key
                    cik_num = company_data.get('cik_str', 0)
                    results.append({
                        'cik': f"{cik_num:010d}",  # Format with leading zeros
                        'ticker': company_data.get('ticker', ''),
                        'title': company_data.get('title', ''),
                        'exchange': company_data.get('exchange', 'N/A')
                    })
                    
                    if len(results) >= limit:
                        break
        
        return results
    
    def get_company_filings(self, cik: str, form_types: List[str] = None, 
                           limit: int = 100) -> Dict[str, Any]:
        """
        Get comprehensive filing history for a company
        """
        try:
            # Ensure CIK is 10 digits with leading zeros
            if len(cik) < 10:
                cik = f"{int(cik):010d}"
            
            url = f"{self.base_url}/submissions/CIK{cik}.json"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            
            # Filter by form types if specified
            if form_types:
                filtered_filings = []
                filings = data.get('filings', {}).get('recent', {})
                
                if filings:
                    for i in range(len(filings.get('form', []))):
                        form_type = filings['form'][i]
                        if form_type in form_types:
                            filing = {
                                'form': form_type,
                                'filingDate': filings['filingDate'][i],
                                'reportDate': filings.get('reportDate', [''])[i],
                                'accessionNumber': filings['accessionNumber'][i],
                                'primaryDocument': filings.get('primaryDocument', [''])[i],
                                'description': self.get_form_description(form_type)
                            }
                            filtered_filings.append(filing)
                            
                            if len(filtered_filings) >= limit:
                                break
                
                data['filtered_filings'] = filtered_filings
            
            return data
            
        except Exception as e:
            print(f"Error fetching filings for CIK {cik}: {e}")
            return {}
    
    def get_form_description(self, form_type: str) -> str:
        """
        Get description for a form type
        """
        for category, forms in self.form_types.items():
            if form_type in forms:
                return forms[form_type]
        return f"SEC Form {form_type}"
    
    def get_watchlist_filings(self, watchlist: List[str], 
                             form_types: List[str] = None,
                             days_back: int = 30) -> List[Dict[str, Any]]:
        """
        Get recent filings for all companies in watchlist
        """
        all_filings = []
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        for ticker in watchlist:
            try:
                # Find company by ticker
                companies = self.search_companies(ticker, limit=1)
                if not companies:
                    continue
                
                company = companies[0]
                cik = company['cik']
                
                # Get filings
                filings_data = self.get_company_filings(cik, form_types, limit=50)
                
                if 'filtered_filings' in filings_data:
                    filings = filings_data['filtered_filings']
                else:
                    # Use all recent filings if no filter
                    recent = filings_data.get('filings', {}).get('recent', {})
                    filings = []
                    
                    if recent:
                        for i in range(min(50, len(recent.get('form', [])))):
                            filing_date_str = recent['filingDate'][i]
                            filing_date = datetime.strptime(filing_date_str, '%Y-%m-%d')
                            
                            if filing_date >= cutoff_date:
                                filings.append({
                                    'form': recent['form'][i],
                                    'filingDate': filing_date_str,
                                    'reportDate': recent.get('reportDate', [''])[i],
                                    'accessionNumber': recent['accessionNumber'][i],
                                    'primaryDocument': recent.get('primaryDocument', [''])[i],
                                    'description': self.get_form_description(recent['form'][i])
                                })
                
                # Add company info to each filing
                for filing in filings:
                    filing.update({
                        'ticker': company['ticker'],
                        'companyName': company['title'],
                        'cik': cik
                    })
                    all_filings.append(filing)
                
                # Rate limiting - SEC allows 10 requests per second
                time.sleep(0.1)
                
            except Exception as e:
                print(f"Error processing {ticker}: {e}")
                continue
        
        # Sort by filing date (most recent first)
        all_filings.sort(key=lambda x: x['filingDate'], reverse=True)
        
        return all_filings
    
    def get_filing_categories(self) -> Dict[str, Dict[str, str]]:
        """
        Get all supported form types organized by category
        """
        return self.form_types
    
    def get_filing_url(self, cik: str, accession_number: str, 
                      primary_document: str = None) -> str:
        """
        Generate direct URL to SEC filing
        """
        # Remove dashes from accession number for URL
        accession_clean = accession_number.replace('-', '')
        
        if primary_document:
            return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_clean}/{primary_document}"
        else:
            return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_clean}/{accession_number}-index.htm"

# Example usage and testing
if __name__ == "__main__":
    # Initialize SEC client
    sec_client = ComprehensiveSECClient()
    
    print("🏛️ AlphaSec Newsletter - Comprehensive SEC Integration")
    print("=" * 60)
    
    # Test company search
    print("\n1. Testing Company Search:")
    apple_results = sec_client.search_companies("AAPL", limit=1)
    if apple_results:
        print(f"   Found: {apple_results[0]['ticker']} - {apple_results[0]['title']}")
        print(f"   CIK: {apple_results[0]['cik']}")
    
    # Test form categories
    print("\n2. Supported Form Categories:")
    categories = sec_client.get_filing_categories()
    for category, forms in categories.items():
        print(f"   📁 {category.replace('_', ' ').title()}: {len(forms)} forms")
    
    # Test watchlist filings
    print("\n3. Testing Watchlist Filings:")
    watchlist = ['AAPL', 'MSFT', 'GOOGL']
    recent_filings = sec_client.get_watchlist_filings(
        watchlist, 
        form_types=['10-K', '10-Q', '8-K'], 
        days_back=30
    )
    
    print(f"   Found {len(recent_filings)} recent filings")
    for filing in recent_filings[:5]:  # Show first 5
        print(f"   • {filing['ticker']} - {filing['form']} ({filing['filingDate']})")
    
    print("\n✅ SEC Integration Test Complete!")

