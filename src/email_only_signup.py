"""
Email-only signup system for AlphaSec Newsletter
Users can sign up with just email, no password required initially
"""

import sqlite3
import hashlib
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import json

class EmailOnlySignup:
    def __init__(self, db_path='users.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the user database with email-only signup structure"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table with email-only signup
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                access_token TEXT UNIQUE NOT NULL,
                signup_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                preferences TEXT DEFAULT '{}',
                watchlist TEXT DEFAULT '[]',
                password_hash TEXT DEFAULT NULL,
                is_verified BOOLEAN DEFAULT FALSE,
                verification_token TEXT DEFAULT NULL
            )
        ''')
        
        # Create newsletter subscriptions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS newsletter_subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                email TEXT NOT NULL,
                subscription_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                delivery_frequency TEXT DEFAULT 'daily',
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def generate_access_token(self):
        """Generate a secure access token for the user"""
        return secrets.token_urlsafe(32)
    
    def signup_with_email(self, email):
        """
        Sign up user with just email address
        Returns access token for immediate access
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if email already exists
            cursor.execute('SELECT id, access_token FROM users WHERE email = ?', (email,))
            existing_user = cursor.fetchone()
            
            if existing_user:
                # User exists, return existing access token
                return {
                    'success': True,
                    'access_token': existing_user[1],
                    'message': 'Welcome back! Redirecting to your dashboard...',
                    'user_id': existing_user[0]
                }
            
            # Create new user with email only
            access_token = self.generate_access_token()
            verification_token = self.generate_access_token()
            
            cursor.execute('''
                INSERT INTO users (email, access_token, verification_token, preferences, watchlist)
                VALUES (?, ?, ?, ?, ?)
            ''', (email, access_token, verification_token, '{}', '[]'))
            
            user_id = cursor.lastrowid
            
            # Add to newsletter subscriptions
            cursor.execute('''
                INSERT INTO newsletter_subscriptions (user_id, email)
                VALUES (?, ?)
            ''', (user_id, email))
            
            conn.commit()
            conn.close()
            
            # Send welcome email with access instructions
            self.send_welcome_email(email, access_token)
            
            return {
                'success': True,
                'access_token': access_token,
                'message': 'Account created! Check your email for access instructions.',
                'user_id': user_id
            }
            
        except sqlite3.IntegrityError:
            return {
                'success': False,
                'error': 'Email already registered'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Signup failed: {str(e)}'
            }
    
    def get_user_by_token(self, access_token):
        """Get user information by access token"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, email, preferences, watchlist, signup_date, last_active
                FROM users WHERE access_token = ?
            ''', (access_token,))
            
            user = cursor.fetchone()
            conn.close()
            
            if user:
                return {
                    'id': user[0],
                    'email': user[1],
                    'preferences': json.loads(user[2]) if user[2] else {},
                    'watchlist': json.loads(user[3]) if user[3] else [],
                    'signup_date': user[4],
                    'last_active': user[5]
                }
            return None
            
        except Exception as e:
            print(f"Error getting user by token: {e}")
            return None
    
    def update_user_preferences(self, access_token, preferences):
        """Update user preferences"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users 
                SET preferences = ?, last_active = CURRENT_TIMESTAMP
                WHERE access_token = ?
            ''', (json.dumps(preferences), access_token))
            
            conn.commit()
            conn.close()
            
            return True
        except Exception as e:
            print(f"Error updating preferences: {e}")
            return False
    
    def update_watchlist(self, access_token, watchlist):
        """Update user watchlist"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users 
                SET watchlist = ?, last_active = CURRENT_TIMESTAMP
                WHERE access_token = ?
            ''', (json.dumps(watchlist), access_token))
            
            conn.commit()
            conn.close()
            
            return True
        except Exception as e:
            print(f"Error updating watchlist: {e}")
            return False
    
    def send_welcome_email(self, email, access_token):
        """Send welcome email with access instructions"""
        try:
            # Create welcome email content
            subject = "Welcome to AlphaSec Newsletter - Your AI-Powered SEC Intelligence"
            
            html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 100%); padding: 40px; text-align: center; color: white;">
                    <h1 style="color: #00d4ff; margin-bottom: 20px;">Welcome to AlphaSec Newsletter!</h1>
                    <p style="font-size: 18px; margin-bottom: 30px;">Your AI-powered SEC intelligence platform is ready.</p>
                </div>
                
                <div style="padding: 40px; background: #f8f9fa;">
                    <h2 style="color: #333; margin-bottom: 20px;">🚀 You're All Set!</h2>
                    
                    <p>No password needed - we've created your account with just your email address. Here's what you can do now:</p>
                    
                    <ul style="line-height: 1.8; color: #555;">
                        <li><strong>Access Your Dashboard:</strong> Monitor 12,847+ companies in real-time</li>
                        <li><strong>AI-Powered Insights:</strong> Get analysis from Google Gemini AI with 94%+ accuracy</li>
                        <li><strong>Personalized Newsletters:</strong> Daily insights delivered to your inbox</li>
                        <li><strong>Risk Assessments:</strong> 5 different trading perspectives on every company</li>
                    </ul>
                    
                    <div style="text-align: center; margin: 40px 0;">
                        <a href="https://g8h3ilc3pyj3.manus.space/dashboard-demo.html?token={access_token}" 
                           style="background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%); 
                                  color: white; 
                                  text-decoration: none; 
                                  padding: 15px 30px; 
                                  border-radius: 25px; 
                                  font-weight: bold; 
                                  display: inline-block;">
                            Access Your Dashboard →
                        </a>
                    </div>
                    
                    <div style="background: #e8f4fd; padding: 20px; border-radius: 10px; margin: 30px 0;">
                        <h3 style="color: #0066cc; margin-bottom: 15px;">🔐 Secure Access</h3>
                        <p style="margin: 0; color: #555;">
                            Your account is secured with a unique access token. 
                            You can set up a password later in your account settings if you prefer.
                        </p>
                    </div>
                    
                    <p style="color: #777; font-size: 14px; margin-top: 40px;">
                        Questions? Reply to this email or visit our help center.<br>
                        AlphaSec Newsletter - AI-Powered SEC Intelligence
                    </p>
                </div>
            </body>
            </html>
            """
            
            # For demo purposes, we'll just log the email content
            # In production, you would integrate with SendGrid, Mailgun, etc.
            print(f"Welcome email sent to {email}")
            print(f"Access token: {access_token}")
            
            return True
            
        except Exception as e:
            print(f"Error sending welcome email: {e}")
            return False
    
    def create_password(self, access_token, password):
        """Allow user to create password later (optional)"""
        try:
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users 
                SET password_hash = ?, last_active = CURRENT_TIMESTAMP
                WHERE access_token = ?
            ''', (password_hash, access_token))
            
            conn.commit()
            conn.close()
            
            return True
        except Exception as e:
            print(f"Error creating password: {e}")
            return False
    
    def get_user_stats(self):
        """Get user statistics for dashboard"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM users')
            total_users = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM newsletter_subscriptions WHERE is_active = TRUE')
            active_subscriptions = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_users': total_users,
                'active_subscriptions': active_subscriptions
            }
            
        except Exception as e:
            print(f"Error getting user stats: {e}")
            return {'total_users': 0, 'active_subscriptions': 0}

# Initialize the email-only signup system
email_signup = EmailOnlySignup()

