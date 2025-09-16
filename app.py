import os
from flask import Flask, render_template, jsonify, request, send_from_directory
from datetime import datetime
import json
import random

app = Flask(__name__, static_folder='static')
app.config['SECRET_KEY'] = 'alphasec-newsletter-2024'

# Sample data for demonstration
SAMPLE_COMPANIES = [
    {"ticker": "AAPL", "name": "Apple Inc.", "sector": "Technology", "confidence": 92},
    {"ticker": "MSFT", "name": "Microsoft Corp.", "sector": "Technology", "confidence": 88},
    {"ticker": "TSLA", "name": "Tesla Inc.", "sector": "Automotive", "confidence": 85},
    {"ticker": "GOOGL", "name": "Alphabet Inc.", "sector": "Technology", "confidence": 91},
    {"ticker": "AMZN", "name": "Amazon.com Inc.", "sector": "E-commerce", "confidence": 87},
    {"ticker": "META", "name": "Meta Platforms Inc.", "sector": "Technology", "confidence": 83},
    {"ticker": "NFLX", "name": "Netflix Inc.", "sector": "Entertainment", "confidence": 79},
    {"ticker": "NVDA", "name": "NVIDIA Corp.", "sector": "Technology", "confidence": 94}
]

SAMPLE_INSIGHTS = [
    {
        "company": "AAPL",
        "insight": "Strong Q4 revenue growth momentum detected in latest 10-Q filing. AI analysis indicates 15% YoY growth potential.",
        "category": "Financial Performance Analysis",
        "confidence": 92,
        "timestamp": "2 minutes ago",
        "priority": "high"
    },
    {
        "company": "TSLA", 
        "insight": "Supply chain risk mitigation progress identified. New partnerships reducing dependency on single suppliers.",
        "category": "Risk Assessment Analysis",
        "confidence": 85,
        "timestamp": "5 minutes ago",
        "priority": "medium"
    },
    {
        "company": "MSFT",
        "insight": "AI cloud services expansion accelerating. Azure revenue growth exceeding market expectations.",
        "category": "Growth Opportunity Analysis", 
        "confidence": 88,
        "timestamp": "8 minutes ago",
        "priority": "high"
    }
]

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

@app.route('/api/dashboard/stats')
def get_dashboard_stats():
    """Get dashboard statistics"""
    stats = {
        "companies_monitored": 12847,
        "insights_generated": 1247,
        "high_confidence_alerts": 47,
        "average_confidence": 89.2,
        "watchlist_companies": 127,
        "new_filings_today": 23,
        "alerts_sent": 89,
        "ai_analyses": 456
    }
    return jsonify(stats)

@app.route('/api/dashboard/insights')
def get_recent_insights():
    """Get recent AI insights"""
    limit = request.args.get('limit', 10, type=int)
    return jsonify({
        "insights": SAMPLE_INSIGHTS[:limit],
        "total": len(SAMPLE_INSIGHTS)
    })

@app.route('/api/dashboard/companies')
def get_watchlist_companies():
    """Get watchlist companies"""
    return jsonify({
        "companies": SAMPLE_COMPANIES,
        "total": len(SAMPLE_COMPANIES)
    })

@app.route('/api/dashboard/live-data')
def get_live_data():
    """Get live dashboard data for real-time updates"""
    current_time = datetime.now()
    
    # Simulate live data with slight variations
    live_data = {
        "timestamp": current_time.isoformat(),
        "companies_monitored": 12847 + random.randint(-5, 10),
        "insights_generated": 1247 + random.randint(0, 5),
        "high_confidence_alerts": 47 + random.randint(-2, 3),
        "average_confidence": round(89.2 + random.uniform(-1.0, 1.5), 1),
        "active_users": random.randint(150, 200),
        "processing_queue": random.randint(0, 15)
    }
    
    return jsonify(live_data)

@app.route('/api/newsletter/subscribe', methods=['POST'])
def subscribe_newsletter():
    """Subscribe to newsletter"""
    data = request.get_json()
    email = data.get('email')
    
    if not email:
        return jsonify({"error": "Email is required"}), 400
    
    # In a real implementation, you'd save to database
    return jsonify({
        "message": "Successfully subscribed to AlphaSec Newsletter!",
        "email": email,
        "features": [
            "All 17 AI Metrics",
            "Unlimited Companies",
            "Daily Newsletters",
            "Real-time Alerts",
            "Risk Assessments"
        ]
    })

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "AlphaSec Newsletter",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

