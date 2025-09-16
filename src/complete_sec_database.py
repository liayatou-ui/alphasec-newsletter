"""
Complete SEC Company Database with Search Functionality
Enables search across all 12,000+ companies in the SEC database
"""

import sqlite3
import requests
import json
import time
from datetime import datetime
import re

class CompleteSECDatabase:
    def __init__(self, db_path='sec_companies.db'):
        self.db_path = db_path
        self.user_agent = 'liayatou@gmail.com'
        self.headers = {
            'User-Agent': self.user_agent,
            'Accept-Encoding': 'gzip, deflate',
            'Host': 'www.sec.gov'
        }
        self.init_database()
    
    def init_database(self):
        """Initialize the complete SEC companies database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create comprehensive companies table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sec_companies (
                cik TEXT PRIMARY KEY,
                ticker TEXT,
                title TEXT NOT NULL,
                exchange TEXT,
                sic TEXT,
                sic_description TEXT,
                category TEXT,
                fiscal_year_end TEXT,
                state_of_incorporation TEXT,
                state_location TEXT,
                business_address TEXT,
                mailing_address TEXT,
                phone TEXT,
                flags TEXT,
                insider_transaction_for_owner_exists INTEGER DEFAULT 0,
                insider_transaction_for_issuer_exists INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                search_text TEXT
            )
        ''')
        
        # Create search index
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_search_text ON sec_companies(search_text)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_ticker ON sec_companies(ticker)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_title ON sec_companies(title)
        ''')
        
        # Create filings tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS company_filings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cik TEXT,
                accession_number TEXT,
                filing_type TEXT,
                filing_date TEXT,
                report_date TEXT,
                file_number TEXT,
                film_number TEXT,
                form_type TEXT,
                size INTEGER,
                is_xbrl BOOLEAN DEFAULT FALSE,
                is_inline_xbrl BOOLEAN DEFAULT FALSE,
                primary_document TEXT,
                primary_doc_description TEXT,
                FOREIGN KEY (cik) REFERENCES sec_companies (cik)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Load companies if database is empty
        if self.get_company_count() == 0:
            self.load_all_sec_companies()
    
    def get_company_count(self):
        """Get total number of companies in database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM sec_companies')
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except:
            return 0
    
    def load_all_sec_companies(self):
        """Load all SEC companies from official SEC API"""
        print("Loading complete SEC company database...")
        
        try:
            # Get company tickers from SEC
            tickers_url = 'https://www.sec.gov/files/company_tickers.json'
            response = requests.get(tickers_url, headers=self.headers)
            response.raise_for_status()
            
            tickers_data = response.json()
            
            # Get company tickers with exchange info
            exchange_url = 'https://www.sec.gov/files/company_tickers_exchange.json'
            try:
                exchange_response = requests.get(exchange_url, headers=self.headers)
                exchange_response.raise_for_status()
                exchange_data = exchange_response.json()
            except:
                exchange_data = {}
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            companies_added = 0
            
            # Process each company
            for key, company in tickers_data.items():
                try:
                    cik = str(company['cik_str']).zfill(10)
                    ticker = company.get('ticker', '').upper()
                    title = company.get('title', '')
                    
                    # Get exchange info if available
                    exchange = ''
                    for ex_key, ex_company in exchange_data.get('data', {}).items():
                        if ex_company.get('cik') == company['cik_str']:
                            exchange = ex_company.get('exchange', '')
                            break
                    
                    # Create search text for full-text search
                    search_text = f"{ticker} {title} {cik}".lower()
                    
                    # Insert company
                    cursor.execute('''
                        INSERT OR REPLACE INTO sec_companies 
                        (cik, ticker, title, exchange, search_text, last_updated)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (cik, ticker, title, exchange, search_text, datetime.now()))
                    
                    companies_added += 1
                    
                    if companies_added % 1000 == 0:
                        print(f"Loaded {companies_added} companies...")
                        conn.commit()
                    
                except Exception as e:
                    print(f"Error processing company {key}: {e}")
                    continue
            
            conn.commit()
            conn.close()
            
            print(f"Successfully loaded {companies_added} companies into database")
            return companies_added
            
        except Exception as e:
            print(f"Error loading SEC companies: {e}")
            return 0
    
    def search_companies(self, query, limit=50):
        """
        Search companies by ticker, name, or CIK
        Returns comprehensive results across all SEC companies
        """
        if not query or len(query.strip()) < 1:
            return []
        
        query = query.strip().lower()
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Multi-stage search for best results
            results = []
            
            # 1. Exact ticker match (highest priority)
            cursor.execute('''
                SELECT cik, ticker, title, exchange, sic_description
                FROM sec_companies 
                WHERE UPPER(ticker) = UPPER(?)
                LIMIT 5
            ''', (query,))
            
            exact_matches = cursor.fetchall()
            for match in exact_matches:
                results.append({
                    'cik': match[0],
                    'ticker': match[1],
                    'title': match[2],
                    'exchange': match[3] or 'N/A',
                    'sic_description': match[4] or 'N/A',
                    'match_type': 'exact_ticker'
                })
            
            # 2. Ticker starts with query
            if len(results) < limit:
                cursor.execute('''
                    SELECT cik, ticker, title, exchange, sic_description
                    FROM sec_companies 
                    WHERE UPPER(ticker) LIKE UPPER(?) || '%'
                    AND UPPER(ticker) != UPPER(?)
                    ORDER BY LENGTH(ticker), ticker
                    LIMIT ?
                ''', (query, query, limit - len(results)))
                
                ticker_matches = cursor.fetchall()
                for match in ticker_matches:
                    results.append({
                        'cik': match[0],
                        'ticker': match[1],
                        'title': match[2],
                        'exchange': match[3] or 'N/A',
                        'sic_description': match[4] or 'N/A',
                        'match_type': 'ticker_prefix'
                    })
            
            # 3. Company name contains query
            if len(results) < limit:
                cursor.execute('''
                    SELECT cik, ticker, title, exchange, sic_description
                    FROM sec_companies 
                    WHERE UPPER(title) LIKE '%' || UPPER(?) || '%'
                    AND (ticker IS NULL OR UPPER(ticker) NOT LIKE UPPER(?) || '%')
                    ORDER BY 
                        CASE WHEN UPPER(title) LIKE UPPER(?) || '%' THEN 1 ELSE 2 END,
                        LENGTH(title), title
                    LIMIT ?
                ''', (query, query, query, limit - len(results)))
                
                name_matches = cursor.fetchall()
                for match in name_matches:
                    results.append({
                        'cik': match[0],
                        'ticker': match[1] or 'N/A',
                        'title': match[2],
                        'exchange': match[3] or 'N/A',
                        'sic_description': match[4] or 'N/A',
                        'match_type': 'company_name'
                    })
            
            # 4. Full-text search in search_text field
            if len(results) < limit:
                cursor.execute('''
                    SELECT cik, ticker, title, exchange, sic_description
                    FROM sec_companies 
                    WHERE search_text LIKE '%' || ? || '%'
                    AND cik NOT IN ({})
                    ORDER BY LENGTH(title), title
                    LIMIT ?
                '''.format(','.join(['?' for _ in results])), 
                [query] + [r['cik'] for r in results] + [limit - len(results)])
                
                fulltext_matches = cursor.fetchall()
                for match in fulltext_matches:
                    results.append({
                        'cik': match[0],
                        'ticker': match[1] or 'N/A',
                        'title': match[2],
                        'exchange': match[3] or 'N/A',
                        'sic_description': match[4] or 'N/A',
                        'match_type': 'fulltext'
                    })
            
            conn.close()
            
            # Remove duplicates while preserving order
            seen_ciks = set()
            unique_results = []
            for result in results:
                if result['cik'] not in seen_ciks:
                    seen_ciks.add(result['cik'])
                    unique_results.append(result)
            
            return unique_results[:limit]
            
        except Exception as e:
            print(f"Error searching companies: {e}")
            return []
    
    def get_company_by_ticker(self, ticker):
        """Get company details by ticker symbol"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT cik, ticker, title, exchange, sic, sic_description,
                       state_of_incorporation, business_address, phone
                FROM sec_companies 
                WHERE UPPER(ticker) = UPPER(?)
            ''', (ticker,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'cik': result[0],
                    'ticker': result[1],
                    'title': result[2],
                    'exchange': result[3] or 'N/A',
                    'sic': result[4] or 'N/A',
                    'sic_description': result[5] or 'N/A',
                    'state_of_incorporation': result[6] or 'N/A',
                    'business_address': result[7] or 'N/A',
                    'phone': result[8] or 'N/A'
                }
            return None
            
        except Exception as e:
            print(f"Error getting company by ticker: {e}")
            return None
    
    def get_company_by_cik(self, cik):
        """Get company details by CIK"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT cik, ticker, title, exchange, sic, sic_description,
                       state_of_incorporation, business_address, phone
                FROM sec_companies 
                WHERE cik = ?
            ''', (str(cik).zfill(10),))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'cik': result[0],
                    'ticker': result[1] or 'N/A',
                    'title': result[2],
                    'exchange': result[3] or 'N/A',
                    'sic': result[4] or 'N/A',
                    'sic_description': result[5] or 'N/A',
                    'state_of_incorporation': result[6] or 'N/A',
                    'business_address': result[7] or 'N/A',
                    'phone': result[8] or 'N/A'
                }
            return None
            
        except Exception as e:
            print(f"Error getting company by CIK: {e}")
            return None
    
    def get_popular_companies(self, limit=20):
        """Get popular/large companies for quick access"""
        popular_tickers = [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'BRK-A',
            'JPM', 'JNJ', 'V', 'PG', 'UNH', 'HD', 'MA', 'DIS', 'PYPL', 'BAC',
            'NFLX', 'ADBE', 'CRM', 'CMCSA', 'XOM', 'VZ', 'KO', 'PFE', 'INTC',
            'WMT', 'T', 'CVX'
        ]
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            placeholders = ','.join(['?' for _ in popular_tickers])
            cursor.execute(f'''
                SELECT cik, ticker, title, exchange
                FROM sec_companies 
                WHERE ticker IN ({placeholders})
                ORDER BY 
                    CASE ticker
                        {' '.join([f"WHEN '{ticker}' THEN {i}" for i, ticker in enumerate(popular_tickers)])}
                        ELSE 999
                    END
                LIMIT ?
            ''', popular_tickers + [limit])
            
            results = cursor.fetchall()
            conn.close()
            
            return [{
                'cik': result[0],
                'ticker': result[1],
                'title': result[2],
                'exchange': result[3] or 'N/A'
            } for result in results]
            
        except Exception as e:
            print(f"Error getting popular companies: {e}")
            return []
    
    def update_company_database(self):
        """Update the company database with latest SEC data"""
        print("Updating SEC company database...")
        return self.load_all_sec_companies()
    
    def get_database_stats(self):
        """Get database statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM sec_companies')
            total_companies = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM sec_companies WHERE ticker IS NOT NULL AND ticker != ""')
            companies_with_tickers = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(DISTINCT exchange) FROM sec_companies WHERE exchange IS NOT NULL')
            exchanges = cursor.fetchone()[0]
            
            cursor.execute('SELECT MAX(last_updated) FROM sec_companies')
            last_updated = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_companies': total_companies,
                'companies_with_tickers': companies_with_tickers,
                'exchanges': exchanges,
                'last_updated': last_updated
            }
            
        except Exception as e:
            print(f"Error getting database stats: {e}")
            return {
                'total_companies': 0,
                'companies_with_tickers': 0,
                'exchanges': 0,
                'last_updated': None
            }

# Initialize the complete SEC database
sec_database = CompleteSECDatabase()

