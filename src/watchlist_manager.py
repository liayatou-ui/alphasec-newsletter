"""
Watchlist Manager for AlphaSec Newsletter
Allows users to add stocks and pull all SEC filing links with comprehensive form type filtering
"""

from flask import Blueprint, request, jsonify, session
from comprehensive_sec_integration import ComprehensiveSECClient
from datetime import datetime, timedelta
import json

watchlist_bp = Blueprint('watchlist', __name__)

# Initialize SEC client
sec_client = ComprehensiveSECClient()

# In-memory storage for demo (replace with database in production)
user_watchlists = {}

@watchlist_bp.route('/api/watchlist/add', methods=['POST'])
def add_to_watchlist():
    """
    Add stock to user's watchlist with comprehensive SEC filing access
    """
    try:
        data = request.get_json()
        user_email = data.get('user_email', 'demo@alphasec.com')
        ticker = data.get('ticker', '').upper().strip()
        
        if not ticker:
            return jsonify({'error': 'Ticker symbol is required'}), 400
        
        # Search for company
        companies = sec_client.search_companies(ticker, limit=1)
        if not companies:
            return jsonify({'error': f'Company {ticker} not found in SEC database'}), 404
        
        company = companies[0]
        
        # Initialize user watchlist if doesn't exist
        if user_email not in user_watchlists:
            user_watchlists[user_email] = []
        
        # Check if already in watchlist
        existing = next((item for item in user_watchlists[user_email] 
                        if item['ticker'] == ticker), None)
        
        if existing:
            return jsonify({'error': f'{ticker} is already in your watchlist'}), 400
        
        # Get recent filings for the company
        recent_filings = sec_client.get_company_filings(
            company['cik'], 
            limit=20
        )
        
        # Create watchlist entry
        watchlist_entry = {
            'ticker': company['ticker'],
            'company_name': company['title'],
            'cik': company['cik'],
            'exchange': company['exchange'],
            'added_date': datetime.now().isoformat(),
            'active': True,
            'filing_preferences': {
                'periodic_reports': True,
                'registration_statements': True,
                'beneficial_ownership': True,
                'insider_trading': True,
                'proxy_materials': True,
                'investment_companies': False,
                'other_forms': False
            }
        }
        
        # Add to watchlist
        user_watchlists[user_email].append(watchlist_entry)
        
        return jsonify({
            'success': True,
            'message': f'{ticker} added to watchlist successfully',
            'company': watchlist_entry,
            'recent_filings_count': len(recent_filings.get('filings', {}).get('recent', {}).get('form', [])),
            'available_forms': sec_client.get_filing_categories()
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to add to watchlist: {str(e)}'}), 500

@watchlist_bp.route('/api/watchlist/filings/<ticker>')
def get_stock_filings():
    """
    Get all SEC filings for a specific stock with comprehensive form type filtering
    """
    try:
        ticker = ticker.upper()
        
        # Get query parameters
        form_types = request.args.getlist('form_types')  # e.g., ?form_types=10-K&form_types=10-Q
        days_back = int(request.args.get('days_back', 365))
        limit = int(request.args.get('limit', 100))
        category = request.args.get('category')  # e.g., 'periodic_reports'
        
        # Find company
        companies = sec_client.search_companies(ticker, limit=1)
        if not companies:
            return jsonify({'error': f'Company {ticker} not found'}), 404
        
        company = companies[0]
        
        # If category specified, get form types for that category
        if category and not form_types:
            categories = sec_client.get_filing_categories()
            if category in categories:
                form_types = list(categories[category].keys())
        
        # Get comprehensive filing data
        filings_data = sec_client.get_company_filings(
            company['cik'], 
            form_types=form_types if form_types else None,
            limit=limit
        )
        
        # Process filings with direct links
        processed_filings = []
        recent_filings = filings_data.get('filings', {}).get('recent', {})
        
        if recent_filings:
            cutoff_date = datetime.now() - timedelta(days=days_back)
            
            for i in range(len(recent_filings.get('form', []))):
                filing_date_str = recent_filings['filingDate'][i]
                filing_date = datetime.strptime(filing_date_str, '%Y-%m-%d')
                
                # Filter by date
                if filing_date >= cutoff_date:
                    form_type = recent_filings['form'][i]
                    accession_number = recent_filings['accessionNumber'][i]
                    primary_document = recent_filings.get('primaryDocument', [''])[i]
                    
                    # Generate direct SEC link
                    filing_url = sec_client.get_filing_url(
                        company['cik'], 
                        accession_number, 
                        primary_document
                    )
                    
                    filing = {
                        'form_type': form_type,
                        'description': sec_client.get_form_description(form_type),
                        'filing_date': filing_date_str,
                        'report_date': recent_filings.get('reportDate', [''])[i],
                        'accession_number': accession_number,
                        'primary_document': primary_document,
                        'sec_url': filing_url,
                        'edgar_url': f"https://www.sec.gov/cgi-bin/viewer?action=view&cik={int(company['cik'])}&accession_number={accession_number}",
                        'category': next((cat for cat, forms in sec_client.get_filing_categories().items() 
                                        if form_type in forms), 'other')
                    }
                    
                    processed_filings.append(filing)
                    
                    if len(processed_filings) >= limit:
                        break
        
        return jsonify({
            'success': True,
            'ticker': ticker,
            'company': company,
            'filings': processed_filings,
            'total_filings': len(processed_filings),
            'filters_applied': {
                'form_types': form_types,
                'category': category,
                'days_back': days_back,
                'limit': limit
            },
            'available_categories': sec_client.get_filing_categories()
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to get filings: {str(e)}'}), 500

@watchlist_bp.route('/api/watchlist/bulk-filings')
def get_watchlist_filings():
    """
    Get recent filings for entire watchlist with form type filtering
    """
    try:
        user_email = request.args.get('user_email', 'demo@alphasec.com')
        form_types = request.args.getlist('form_types')
        days_back = int(request.args.get('days_back', 7))
        
        # Get user's watchlist
        if user_email not in user_watchlists:
            return jsonify({'error': 'No watchlist found for user'}), 404
        
        watchlist = user_watchlists[user_email]
        active_tickers = [item['ticker'] for item in watchlist if item['active']]
        
        if not active_tickers:
            return jsonify({
                'success': True,
                'filings': [],
                'message': 'No active stocks in watchlist'
            })
        
        # Get filings for all watchlist stocks
        all_filings = sec_client.get_watchlist_filings(
            active_tickers,
            form_types=form_types if form_types else None,
            days_back=days_back
        )
        
        # Add direct links to each filing
        for filing in all_filings:
            filing['sec_url'] = sec_client.get_filing_url(
                filing['cik'],
                filing['accessionNumber'],
                filing.get('primaryDocument')
            )
            filing['category'] = next((cat for cat, forms in sec_client.get_filing_categories().items() 
                                    if filing['form'] in forms), 'other')
        
        return jsonify({
            'success': True,
            'watchlist_tickers': active_tickers,
            'filings': all_filings,
            'total_filings': len(all_filings),
            'filters_applied': {
                'form_types': form_types,
                'days_back': days_back
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to get watchlist filings: {str(e)}'}), 500

@watchlist_bp.route('/api/watchlist/form-types')
def get_form_types():
    """
    Get all available SEC form types organized by category
    """
    try:
        categories = sec_client.get_filing_categories()
        
        # Add counts and examples
        enhanced_categories = {}
        for category, forms in categories.items():
            enhanced_categories[category] = {
                'name': category.replace('_', ' ').title(),
                'count': len(forms),
                'forms': forms,
                'examples': list(forms.keys())[:3]  # First 3 as examples
            }
        
        return jsonify({
            'success': True,
            'categories': enhanced_categories,
            'total_forms': sum(len(forms) for forms in categories.values())
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to get form types: {str(e)}'}), 500

@watchlist_bp.route('/api/watchlist/preferences', methods=['POST'])
def update_filing_preferences():
    """
    Update user's filing preferences for their watchlist
    """
    try:
        data = request.get_json()
        user_email = data.get('user_email', 'demo@alphasec.com')
        ticker = data.get('ticker', '').upper()
        preferences = data.get('preferences', {})
        
        if user_email not in user_watchlists:
            return jsonify({'error': 'No watchlist found for user'}), 404
        
        # Find and update the stock's preferences
        watchlist = user_watchlists[user_email]
        stock_entry = next((item for item in watchlist if item['ticker'] == ticker), None)
        
        if not stock_entry:
            return jsonify({'error': f'{ticker} not found in watchlist'}), 404
        
        # Update preferences
        stock_entry['filing_preferences'].update(preferences)
        stock_entry['preferences_updated'] = datetime.now().isoformat()
        
        return jsonify({
            'success': True,
            'message': f'Filing preferences updated for {ticker}',
            'preferences': stock_entry['filing_preferences']
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to update preferences: {str(e)}'}), 500

@watchlist_bp.route('/api/watchlist/view')
def view_watchlist():
    """
    View user's complete watchlist with filing statistics
    """
    try:
        user_email = request.args.get('user_email', 'demo@alphasec.com')
        
        if user_email not in user_watchlists:
            return jsonify({
                'success': True,
                'watchlist': [],
                'message': 'No watchlist found for user'
            })
        
        watchlist = user_watchlists[user_email]
        
        # Add recent filing counts to each stock
        enhanced_watchlist = []
        for stock in watchlist:
            try:
                # Get recent filing count
                recent_filings = sec_client.get_company_filings(stock['cik'], limit=10)
                filing_count = len(recent_filings.get('filings', {}).get('recent', {}).get('form', []))
                
                stock_info = stock.copy()
                stock_info['recent_filings_count'] = filing_count
                enhanced_watchlist.append(stock_info)
                
            except Exception as e:
                stock_info = stock.copy()
                stock_info['recent_filings_count'] = 0
                stock_info['error'] = str(e)
                enhanced_watchlist.append(stock_info)
        
        return jsonify({
            'success': True,
            'watchlist': enhanced_watchlist,
            'total_stocks': len(enhanced_watchlist),
            'active_stocks': len([s for s in enhanced_watchlist if s['active']])
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to get watchlist: {str(e)}'}), 500

@watchlist_bp.route('/api/watchlist/status', methods=['POST'])
def update_watchlist_status():
    """
    Update the status of a stock in the watchlist (Active/Paused)
    """
    try:
        data = request.get_json()
        user_email = data.get('user_email', 'demo@alphasec.com')
        ticker = data.get('ticker', '').upper()
        status = data.get('status', 'active').lower()  # active or paused
        
        if user_email not in user_watchlists:
            return jsonify({'error': 'No watchlist found for user'}), 404
        
        # Find and update the stock's status
        watchlist = user_watchlists[user_email]
        stock_entry = next((item for item in watchlist if item['ticker'] == ticker), None)
        
        if not stock_entry:
            return jsonify({'error': f'{ticker} not found in watchlist'}), 404
        
        # Update status
        stock_entry['active'] = (status == 'active')
        stock_entry['status_updated'] = datetime.now().isoformat()
        
        return jsonify({
            'success': True,
            'message': f'{ticker} status updated to {status}',
            'ticker': ticker,
            'new_status': status,
            'active': stock_entry['active']
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to update status: {str(e)}'}), 500

@watchlist_bp.route('/api/watchlist/remove', methods=['POST'])
def remove_from_watchlist():
    """
    Remove a stock from the watchlist
    """
    try:
        data = request.get_json()
        user_email = data.get('user_email', 'demo@alphasec.com')
        ticker = data.get('ticker', '').upper()
        
        if user_email not in user_watchlists:
            return jsonify({'error': 'No watchlist found for user'}), 404
        
        # Find and remove the stock
        watchlist = user_watchlists[user_email]
        original_length = len(watchlist)
        user_watchlists[user_email] = [item for item in watchlist if item['ticker'] != ticker]
        
        if len(user_watchlists[user_email]) == original_length:
            return jsonify({'error': f'{ticker} not found in watchlist'}), 404
        
        return jsonify({
            'success': True,
            'message': f'{ticker} removed from watchlist',
            'ticker': ticker,
            'remaining_count': len(user_watchlists[user_email])
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to remove from watchlist: {str(e)}'}), 500

@watchlist_bp.route('/api/watchlist/manage')
def manage_watchlist():
    """
    Get watchlist management interface data
    """
    try:
        user_email = request.args.get('user_email', 'demo@alphasec.com')
        
        # Get current watchlist
        watchlist_response = view_watchlist()
        watchlist_data = watchlist_response.get_json()
        
        # Get available sectors/industries
        sectors = {
            'Technology': ['AAPL', 'MSFT', 'GOOGL', 'META', 'NVDA'],
            'Automotive': ['TSLA', 'F', 'GM'],
            'Financial': ['JPM', 'BAC', 'WFC'],
            'Healthcare': ['JNJ', 'PFE', 'UNH'],
            'Consumer': ['AMZN', 'WMT', 'HD']
        }
        
        # Get trending companies
        trending = [
            {'ticker': 'NVDA', 'company': 'NVIDIA Corporation', 'trend': '+15.2%'},
            {'ticker': 'TSLA', 'company': 'Tesla Inc.', 'trend': '+8.7%'},
            {'ticker': 'META', 'company': 'Meta Platforms Inc.', 'trend': '+12.1%'}
        ]
        
        return jsonify({
            'success': True,
            'current_watchlist': watchlist_data.get('watchlist', []),
            'sectors': sectors,
            'trending_companies': trending,
            'max_watchlist_size': 50,
            'current_size': len(watchlist_data.get('watchlist', []))
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to get management data: {str(e)}'}), 500

# Demo data initialization
def initialize_demo_data():
    """Initialize demo watchlist data"""
    demo_email = 'demo@alphasec.com'
    if demo_email not in user_watchlists:
        user_watchlists[demo_email] = [
            {
                'ticker': 'AAPL',
                'company_name': 'Apple Inc.',
                'cik': '0000320193',
                'exchange': 'NASDAQ',
                'sector': 'Technology',
                'added_date': datetime.now().isoformat(),
                'active': True,
                'filing_preferences': {
                    'periodic_reports': True,
                    'registration_statements': False,
                    'beneficial_ownership': True,
                    'insider_trading': True,
                    'proxy_materials': True,
                    'investment_companies': False,
                    'other_forms': False
                }
            },
            {
                'ticker': 'TSLA',
                'company_name': 'Tesla Inc.',
                'cik': '0001318605',
                'exchange': 'NASDAQ',
                'sector': 'Automotive',
                'added_date': datetime.now().isoformat(),
                'active': True,
                'filing_preferences': {
                    'periodic_reports': True,
                    'registration_statements': False,
                    'beneficial_ownership': False,
                    'insider_trading': True,
                    'proxy_materials': False,
                    'investment_companies': False,
                    'other_forms': False
                }
            },
            {
                'ticker': 'MSFT',
                'company_name': 'Microsoft Corp.',
                'cik': '0000789019',
                'exchange': 'NASDAQ',
                'sector': 'Technology',
                'added_date': datetime.now().isoformat(),
                'active': True,
                'filing_preferences': {
                    'periodic_reports': True,
                    'registration_statements': False,
                    'beneficial_ownership': False,
                    'insider_trading': True,
                    'proxy_materials': False,
                    'investment_companies': False,
                    'other_forms': False
                }
            },
            {
                'ticker': 'GOOGL',
                'company_name': 'Alphabet Inc.',
                'cik': '0001652044',
                'exchange': 'NASDAQ',
                'sector': 'Technology',
                'added_date': datetime.now().isoformat(),
                'active': False,  # Paused
                'filing_preferences': {
                    'periodic_reports': True,
                    'registration_statements': False,
                    'beneficial_ownership': True,
                    'insider_trading': True,
                    'proxy_materials': True,
                    'investment_companies': False,
                    'other_forms': False
                }
            }
        ]

# Initialize demo data when module loads
initialize_demo_data()

