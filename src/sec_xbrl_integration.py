"""
SEC XBRL Data APIs Integration for AlphaSec Newsletter
Provides access to structured financial data from SEC filings
"""

import requests
import json
from datetime import datetime, timedelta
import time
from typing import Dict, List, Optional, Any
import pandas as pd

class SECXBRLClient:
    """
    Comprehensive SEC XBRL API client for structured financial data
    """
    
    def __init__(self, user_email: str = "liayatou@gmail.com"):
        self.base_url = "https://data.sec.gov"
        self.headers = {
            'User-Agent': user_email,
            'Accept-Encoding': 'gzip, deflate',
            'Host': 'data.sec.gov'
        }
        
        # Common US-GAAP financial concepts
        self.financial_concepts = {
            # Balance Sheet
            'Assets': 'Assets',
            'AssetsCurrent': 'AssetsCurrent',
            'Cash': 'CashAndCashEquivalentsAtCarryingValue',
            'Inventory': 'InventoryNet',
            'Liabilities': 'Liabilities',
            'LiabilitiesCurrent': 'LiabilitiesCurrent',
            'AccountsPayable': 'AccountsPayableCurrent',
            'Debt': 'DebtCurrent',
            'LongTermDebt': 'LongTermDebtNoncurrent',
            'Equity': 'StockholdersEquity',
            
            # Income Statement
            'Revenue': 'Revenues',
            'NetSales': 'SalesRevenueNet',
            'GrossProfit': 'GrossProfit',
            'OperatingIncome': 'OperatingIncomeLoss',
            'NetIncome': 'NetIncomeLoss',
            'EPS': 'EarningsPerShareBasic',
            'EPSDiluted': 'EarningsPerShareDiluted',
            
            # Cash Flow
            'OperatingCashFlow': 'NetCashProvidedByUsedInOperatingActivities',
            'InvestingCashFlow': 'NetCashProvidedByUsedInInvestingActivities',
            'FinancingCashFlow': 'NetCashProvidedByUsedInFinancingActivities',
            'FreeCashFlow': 'NetCashProvidedByUsedInOperatingActivities',  # Approximation
            
            # Key Ratios Components
            'SharesOutstanding': 'CommonStockSharesOutstanding',
            'WeightedAverageShares': 'WeightedAverageNumberOfSharesOutstandingBasic',
            'BookValue': 'StockholdersEquity',
            'TotalDebt': 'DebtAndCapitalLeaseObligations',
            
            # Other Important Metrics
            'ResearchDevelopment': 'ResearchAndDevelopmentExpense',
            'CapitalExpenditures': 'PaymentsToAcquirePropertyPlantAndEquipment',
            'Depreciation': 'DepreciationDepletionAndAmortization',
            'InterestExpense': 'InterestExpense',
            'TaxExpense': 'IncomeTaxExpenseBenefit'
        }
        
        # Period formats for different data types
        self.period_formats = {
            'annual': 'CY{}',      # CY2023
            'quarterly': 'CY{}Q{}', # CY2023Q1
            'instant': 'CY{}Q{}I'   # CY2023Q1I
        }
    
    def get_company_submissions(self, cik: str) -> Dict[str, Any]:
        """
        Get complete filing history for a company
        """
        try:
            # Ensure CIK is 10 digits with leading zeros
            if len(cik) < 10:
                cik = f"{int(cik):010d}"
            
            url = f"{self.base_url}/submissions/CIK{cik}.json"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            print(f"Error fetching submissions for CIK {cik}: {e}")
            return {}
    
    def get_company_concept(self, cik: str, taxonomy: str, concept: str) -> Dict[str, Any]:
        """
        Get all XBRL disclosures for a single company and concept
        
        Args:
            cik: Company CIK (10 digits with leading zeros)
            taxonomy: Taxonomy (e.g., 'us-gaap', 'ifrs-full', 'dei')
            concept: Concept tag (e.g., 'AccountsPayableCurrent', 'Assets')
        """
        try:
            if len(cik) < 10:
                cik = f"{int(cik):010d}"
            
            url = f"{self.base_url}/api/xbrl/companyconcept/CIK{cik}/{taxonomy}/{concept}.json"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            print(f"Error fetching concept {concept} for CIK {cik}: {e}")
            return {}
    
    def get_company_facts(self, cik: str) -> Dict[str, Any]:
        """
        Get all company concepts data for a company in a single API call
        """
        try:
            if len(cik) < 10:
                cik = f"{int(cik):010d}"
            
            url = f"{self.base_url}/api/xbrl/companyfacts/CIK{cik}.json"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            print(f"Error fetching company facts for CIK {cik}: {e}")
            return {}
    
    def get_xbrl_frames(self, taxonomy: str, concept: str, unit: str, period: str) -> Dict[str, Any]:
        """
        Get aggregated data across companies for a specific concept and period
        
        Args:
            taxonomy: Taxonomy (e.g., 'us-gaap')
            concept: Concept tag (e.g., 'AccountsPayableCurrent')
            unit: Unit of measure (e.g., 'USD', 'shares', 'pure')
            period: Period format (e.g., 'CY2023Q1I', 'CY2023', 'CY2023Q1')
        """
        try:
            url = f"{self.base_url}/api/xbrl/frames/{taxonomy}/{concept}/{unit}/{period}.json"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            print(f"Error fetching frames for {concept} {period}: {e}")
            return {}
    
    def get_financial_metrics(self, cik: str, metrics: List[str] = None) -> Dict[str, Any]:
        """
        Get key financial metrics for a company
        """
        if metrics is None:
            metrics = ['Assets', 'Revenue', 'NetIncome', 'Cash', 'Debt']
        
        try:
            # Get all company facts first (more efficient than individual calls)
            company_facts = self.get_company_facts(cik)
            
            if not company_facts:
                return {}
            
            financial_data = {}
            facts = company_facts.get('facts', {})
            us_gaap = facts.get('us-gaap', {})
            
            for metric in metrics:
                concept = self.financial_concepts.get(metric, metric)
                
                if concept in us_gaap:
                    concept_data = us_gaap[concept]
                    
                    # Get the most recent values for different units
                    units_data = {}
                    for unit, unit_facts in concept_data.get('units', {}).items():
                        if unit_facts:
                            # Sort by end date to get most recent
                            sorted_facts = sorted(unit_facts, 
                                                key=lambda x: x.get('end', ''), 
                                                reverse=True)
                            
                            recent_facts = sorted_facts[:4]  # Last 4 periods
                            units_data[unit] = recent_facts
                    
                    if units_data:
                        financial_data[metric] = {
                            'concept': concept,
                            'label': concept_data.get('label', concept),
                            'description': concept_data.get('description', ''),
                            'units': units_data
                        }
            
            return {
                'cik': cik,
                'company_name': company_facts.get('entityName', ''),
                'metrics': financial_data,
                'retrieved_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting financial metrics for CIK {cik}: {e}")
            return {}
    
    def get_peer_comparison(self, concept: str, period: str, unit: str = 'USD', 
                           limit: int = 50) -> Dict[str, Any]:
        """
        Get peer comparison data for a specific financial concept
        """
        try:
            frames_data = self.get_xbrl_frames('us-gaap', concept, unit, period)
            
            if not frames_data or 'data' not in frames_data:
                return {}
            
            # Process and sort the data
            companies_data = []
            for item in frames_data['data'][:limit]:
                companies_data.append({
                    'cik': f"{item['cik']:010d}",
                    'entity_name': item.get('entityName', ''),
                    'value': item.get('val', 0),
                    'start_date': item.get('start', ''),
                    'end_date': item.get('end', ''),
                    'filed_date': item.get('filed', ''),
                    'form': item.get('form', ''),
                    'frame': item.get('frame', '')
                })
            
            # Sort by value (descending)
            companies_data.sort(key=lambda x: x['value'], reverse=True)
            
            # Calculate statistics
            values = [item['value'] for item in companies_data if item['value']]
            stats = {}
            if values:
                stats = {
                    'count': len(values),
                    'mean': sum(values) / len(values),
                    'median': sorted(values)[len(values) // 2],
                    'min': min(values),
                    'max': max(values),
                    'total': sum(values)
                }
            
            return {
                'concept': concept,
                'period': period,
                'unit': unit,
                'companies': companies_data,
                'statistics': stats,
                'retrieved_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting peer comparison for {concept}: {e}")
            return {}
    
    def get_time_series(self, cik: str, concept: str, periods: int = 8) -> Dict[str, Any]:
        """
        Get time series data for a specific company and concept
        """
        try:
            concept_data = self.get_company_concept(cik, 'us-gaap', concept)
            
            if not concept_data or 'units' not in concept_data:
                return {}
            
            # Process time series for USD values (most common)
            time_series = []
            for unit, unit_facts in concept_data['units'].items():
                if 'USD' in unit or unit == 'pure':
                    # Sort by end date
                    sorted_facts = sorted(unit_facts, 
                                        key=lambda x: x.get('end', ''), 
                                        reverse=True)
                    
                    for fact in sorted_facts[:periods]:
                        time_series.append({
                            'end_date': fact.get('end', ''),
                            'start_date': fact.get('start', ''),
                            'value': fact.get('val', 0),
                            'unit': unit,
                            'form': fact.get('form', ''),
                            'filed_date': fact.get('filed', ''),
                            'frame': fact.get('frame', '')
                        })
                    break  # Use first available unit
            
            # Sort by end date (most recent first)
            time_series.sort(key=lambda x: x['end_date'], reverse=True)
            
            return {
                'cik': cik,
                'concept': concept,
                'label': concept_data.get('label', concept),
                'description': concept_data.get('description', ''),
                'time_series': time_series[:periods],
                'retrieved_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting time series for {concept}: {e}")
            return {}
    
    def get_quarterly_trends(self, cik: str, metrics: List[str] = None, 
                           quarters: int = 8) -> Dict[str, Any]:
        """
        Get quarterly trends for key financial metrics
        """
        if metrics is None:
            metrics = ['Revenue', 'NetIncome', 'Assets', 'Cash']
        
        try:
            trends_data = {}
            
            for metric in metrics:
                concept = self.financial_concepts.get(metric, metric)
                time_series = self.get_time_series(cik, concept, quarters)
                
                if time_series and time_series.get('time_series'):
                    # Calculate growth rates
                    series = time_series['time_series']
                    for i in range(len(series) - 1):
                        current = series[i]['value']
                        previous = series[i + 1]['value']
                        
                        if previous and previous != 0:
                            growth_rate = ((current - previous) / abs(previous)) * 100
                            series[i]['growth_rate'] = round(growth_rate, 2)
                        else:
                            series[i]['growth_rate'] = None
                    
                    trends_data[metric] = time_series
                
                # Rate limiting
                time.sleep(0.1)
            
            return {
                'cik': cik,
                'trends': trends_data,
                'retrieved_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting quarterly trends for CIK {cik}: {e}")
            return {}
    
    def get_available_concepts(self, cik: str) -> List[str]:
        """
        Get list of available financial concepts for a company
        """
        try:
            company_facts = self.get_company_facts(cik)
            
            if not company_facts or 'facts' not in company_facts:
                return []
            
            us_gaap = company_facts['facts'].get('us-gaap', {})
            return list(us_gaap.keys())
            
        except Exception as e:
            print(f"Error getting available concepts for CIK {cik}: {e}")
            return []

# Example usage and testing
if __name__ == "__main__":
    # Initialize XBRL client
    xbrl_client = SECXBRLClient()
    
    print("🏛️ AlphaSec Newsletter - SEC XBRL Integration")
    print("=" * 60)
    
    # Test with Apple (AAPL)
    apple_cik = "0000320193"
    
    print(f"\n1. Testing Financial Metrics for Apple (CIK: {apple_cik}):")
    financial_metrics = xbrl_client.get_financial_metrics(
        apple_cik, 
        ['Assets', 'Revenue', 'NetIncome', 'Cash']
    )
    
    if financial_metrics and 'metrics' in financial_metrics:
        print(f"   Company: {financial_metrics['company_name']}")
        for metric, data in financial_metrics['metrics'].items():
            print(f"   📊 {metric}: {data['label']}")
            
            # Show most recent USD value
            usd_data = data['units'].get('USD', [])
            if usd_data:
                recent = usd_data[0]
                value = recent.get('val', 0)
                end_date = recent.get('end', '')
                print(f"      Latest: ${value:,.0f} (as of {end_date})")
    
    print(f"\n2. Testing Time Series for Revenue:")
    revenue_series = xbrl_client.get_time_series(apple_cik, 'Revenues', 4)
    
    if revenue_series and revenue_series.get('time_series'):
        print(f"   📈 Revenue Trend:")
        for period in revenue_series['time_series']:
            value = period.get('value', 0)
            end_date = period.get('end_date', '')
            growth = period.get('growth_rate')
            growth_str = f" ({growth:+.1f}%)" if growth is not None else ""
            print(f"      {end_date}: ${value:,.0f}{growth_str}")
    
    print(f"\n3. Testing Peer Comparison for Assets:")
    peer_data = xbrl_client.get_peer_comparison('Assets', 'CY2023', limit=10)
    
    if peer_data and peer_data.get('companies'):
        print(f"   🏢 Top 10 Companies by Assets (2023):")
        for i, company in enumerate(peer_data['companies'][:5], 1):
            name = company['entity_name'][:30]
            value = company['value']
            print(f"      {i}. {name}: ${value:,.0f}")
    
    print("\n✅ SEC XBRL Integration Test Complete!")

