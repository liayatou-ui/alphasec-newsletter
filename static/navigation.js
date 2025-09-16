// Unified Navigation Component for SEC Newsletter Pro
// This script provides consistent navigation across all pages

class SECNavigation {
    constructor() {
        this.currentPage = this.getCurrentPage();
        this.isAuthenticated = this.checkAuthentication();
        this.userInfo = this.getUserInfo();
        this.init();
    }

    getCurrentPage() {
        const path = window.location.pathname;
        if (path.includes('features')) return 'features';
        if (path.includes('pricing')) return 'pricing';
        if (path.includes('api')) return 'api';
        if (path.includes('user-guide')) return 'user-guide';
        if (path.includes('login')) return 'login';
        if (path.includes('signup')) return 'signup';
        if (path.includes('dashboard')) return 'dashboard';
        if (path.includes('demo-dashboard')) return 'demo-dashboard';
        if (path.includes('privacy-policy')) return 'privacy';
        if (path.includes('terms-of-service')) return 'terms';
        if (path.includes('help-center')) return 'help';
        return 'home';
    }

    checkAuthentication() {
        return localStorage.getItem('authToken') !== null;
    }

    getUserInfo() {
        const userInfo = localStorage.getItem('userInfo');
        return userInfo ? JSON.parse(userInfo) : null;
    }

    init() {
        this.addNavigationToPage();
        this.addBackToHomeLinks();
        this.addWorkflowConnections();
    }

    addNavigationToPage() {
        // Add navigation header if not already present
        if (!document.querySelector('.sec-nav-header')) {
            this.insertNavigationHeader();
        }

        // Add footer navigation if not already present
        if (!document.querySelector('.sec-nav-footer')) {
            this.insertNavigationFooter();
        }
    }

    insertNavigationHeader() {
        const header = document.createElement('div');
        header.className = 'sec-nav-header bg-white shadow-sm border-b border-slate-200 sticky top-0 z-50';
        header.innerHTML = `
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div class="flex justify-between items-center py-4">
                    <div class="flex items-center space-x-2">
                        <div class="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
                            <span class="text-white font-bold text-lg">📊</span>
                        </div>
                        <a href="/" class="text-xl font-bold text-slate-900 hover:text-blue-600 transition-colors">SEC Newsletter Pro</a>
                    </div>
                    
                    <!-- Desktop Navigation -->
                    <nav class="hidden md:flex items-center space-x-6">
                        <a href="/features.html" class="nav-link ${this.currentPage === 'features' ? 'active' : ''}">Features</a>
                        <a href="/pricing.html" class="nav-link ${this.currentPage === 'pricing' ? 'active' : ''}">Pricing</a>
                        <a href="/api.html" class="nav-link ${this.currentPage === 'api' ? 'active' : ''}">API</a>
                        <a href="/user-guide.html" class="nav-link ${this.currentPage === 'user-guide' ? 'active' : ''}">User Guide</a>
                        
                        <div class="flex items-center space-x-4 border-l border-slate-200 pl-6">
                            ${this.isAuthenticated ? this.getAuthenticatedNav() : this.getUnauthenticatedNav()}
                        </div>
                    </nav>

                    <!-- Mobile Menu Button -->
                    <div class="md:hidden">
                        <button id="mobileMenuToggle" class="p-2 rounded-md text-slate-600 hover:text-blue-600 hover:bg-slate-100">
                            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"></path>
                            </svg>
                        </button>
                    </div>
                </div>

                <!-- Mobile Menu -->
                <div id="mobileMenu" class="md:hidden hidden border-t border-slate-200 py-4">
                    <div class="space-y-2">
                        <a href="/features.html" class="mobile-nav-link ${this.currentPage === 'features' ? 'active' : ''}">📋 Features</a>
                        <a href="/pricing.html" class="mobile-nav-link ${this.currentPage === 'pricing' ? 'active' : ''}">💰 Pricing</a>
                        <a href="/api.html" class="mobile-nav-link ${this.currentPage === 'api' ? 'active' : ''}">🔗 API</a>
                        <a href="/user-guide.html" class="mobile-nav-link ${this.currentPage === 'user-guide' ? 'active' : ''}">📖 User Guide</a>
                        <div class="border-t border-slate-200 pt-2 mt-2">
                            ${this.isAuthenticated ? this.getMobileAuthenticatedNav() : this.getMobileUnauthenticatedNav()}
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Insert at the beginning of body
        document.body.insertBefore(header, document.body.firstChild);

        // Add event listeners
        this.addNavigationEventListeners();
    }

    getAuthenticatedNav() {
        return `
            <div class="flex items-center space-x-2">
                <div class="w-8 h-8 bg-slate-200 rounded-full flex items-center justify-center">
                    <span class="text-slate-600 text-sm font-medium">${this.userInfo?.name?.split(' ').map(n => n[0]).join('') || 'U'}</span>
                </div>
                <span class="text-sm text-slate-600">${this.userInfo?.name || 'User'}</span>
            </div>
            <a href="/demo-dashboard.html" class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">Dashboard</a>
            <button onclick="secNav.logout()" class="text-slate-600 hover:text-red-600 transition-colors">Logout</button>
        `;
    }

    getUnauthenticatedNav() {
        return `
            <a href="/login.html" class="text-slate-600 hover:text-blue-600 transition-colors">Login</a>
            <a href="/signup.html" class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">Sign Up</a>
            <a href="/demo-dashboard.html" class="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors">Demo</a>
        `;
    }

    getMobileAuthenticatedNav() {
        return `
            <a href="/demo-dashboard.html" class="mobile-nav-link bg-blue-50 text-blue-600">📊 Dashboard</a>
            <button onclick="secNav.logout()" class="mobile-nav-link text-red-600 w-full text-left">🚪 Logout</button>
        `;
    }

    getMobileUnauthenticatedNav() {
        return `
            <a href="/login.html" class="mobile-nav-link">🔐 Login</a>
            <a href="/signup.html" class="mobile-nav-link bg-blue-50 text-blue-600">🚀 Sign Up</a>
            <a href="/demo-dashboard.html" class="mobile-nav-link bg-green-50 text-green-600">🎯 Try Demo</a>
        `;
    }

    insertNavigationFooter() {
        const footer = document.createElement('footer');
        footer.className = 'sec-nav-footer bg-slate-900 text-white py-12 mt-16';
        footer.innerHTML = `
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div class="grid grid-cols-1 md:grid-cols-4 gap-8">
                    <div>
                        <div class="flex items-center space-x-2 mb-4">
                            <div class="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
                                <span class="text-white font-bold text-lg">📊</span>
                            </div>
                            <span class="text-xl font-bold">SEC Newsletter Pro</span>
                        </div>
                        <p class="text-slate-400">AI-powered SEC filing insights delivered to your inbox.</p>
                    </div>
                    
                    <div>
                        <h3 class="font-semibold mb-4">Product</h3>
                        <div class="space-y-2">
                            <a href="/features.html" class="block text-slate-400 hover:text-white transition-colors">Features</a>
                            <a href="/pricing.html" class="block text-slate-400 hover:text-white transition-colors">Pricing</a>
                            <a href="/api.html" class="block text-slate-400 hover:text-white transition-colors">API</a>
                            <a href="/demo-dashboard.html" class="block text-slate-400 hover:text-white transition-colors">Demo</a>
                        </div>
                    </div>
                    
                    <div>
                        <h3 class="font-semibold mb-4">Resources</h3>
                        <div class="space-y-2">
                            <a href="/user-guide.html" class="block text-slate-400 hover:text-white transition-colors">User Guide</a>
                            <a href="/help-center.html" class="block text-slate-400 hover:text-white transition-colors">Help Center</a>
                            <a href="/api.html" class="block text-slate-400 hover:text-white transition-colors">Documentation</a>
                        </div>
                    </div>
                    
                    <div>
                        <h3 class="font-semibold mb-4">Legal</h3>
                        <div class="space-y-2">
                            <a href="/privacy-policy.html" class="block text-slate-400 hover:text-white transition-colors">Privacy Policy</a>
                            <a href="/terms-of-service.html" class="block text-slate-400 hover:text-white transition-colors">Terms of Service</a>
                        </div>
                    </div>
                </div>
                
                <div class="border-t border-slate-800 mt-8 pt-8 text-center text-slate-400">
                    <p>&copy; 2024 SEC Newsletter Pro. All rights reserved.</p>
                </div>
            </div>
        `;

        document.body.appendChild(footer);
    }

    addNavigationEventListeners() {
        // Mobile menu toggle
        const mobileMenuToggle = document.getElementById('mobileMenuToggle');
        const mobileMenu = document.getElementById('mobileMenu');
        
        if (mobileMenuToggle && mobileMenu) {
            mobileMenuToggle.addEventListener('click', () => {
                mobileMenu.classList.toggle('hidden');
            });
        }
    }

    addBackToHomeLinks() {
        // Add back to home links on standalone pages
        const standalonePages = ['privacy', 'terms', 'help'];
        if (standalonePages.includes(this.currentPage)) {
            const backLink = document.createElement('div');
            backLink.className = 'fixed bottom-4 right-4 z-50';
            backLink.innerHTML = `
                <a href="/" class="bg-blue-600 text-white px-4 py-2 rounded-lg shadow-lg hover:bg-blue-700 transition-colors flex items-center space-x-2">
                    <span>←</span>
                    <span>Back to Home</span>
                </a>
            `;
            document.body.appendChild(backLink);
        }
    }

    addWorkflowConnections() {
        // Add workflow connection buttons based on current page
        this.addPageSpecificConnections();
    }

    addPageSpecificConnections() {
        switch (this.currentPage) {
            case 'features':
                this.addFeaturePageConnections();
                break;
            case 'pricing':
                this.addPricingPageConnections();
                break;
            case 'api':
                this.addAPIPageConnections();
                break;
            case 'user-guide':
                this.addUserGuideConnections();
                break;
        }
    }

    addFeaturePageConnections() {
        // Add "Try Demo" and "See Pricing" buttons to features page
        const connectionBar = document.createElement('div');
        connectionBar.className = 'fixed bottom-4 left-1/2 transform -translate-x-1/2 z-50';
        connectionBar.innerHTML = `
            <div class="bg-white shadow-lg rounded-lg p-4 flex space-x-4 border border-slate-200">
                <a href="/demo-dashboard.html" class="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors">
                    🎯 Try Demo
                </a>
                <a href="/pricing.html" class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">
                    💰 See Pricing
                </a>
            </div>
        `;
        document.body.appendChild(connectionBar);
    }

    addPricingPageConnections() {
        // Add "Try Demo" and "Sign Up" buttons to pricing page
        const connectionBar = document.createElement('div');
        connectionBar.className = 'fixed bottom-4 left-1/2 transform -translate-x-1/2 z-50';
        connectionBar.innerHTML = `
            <div class="bg-white shadow-lg rounded-lg p-4 flex space-x-4 border border-slate-200">
                <a href="/demo-dashboard.html" class="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors">
                    🎯 Try Demo
                </a>
                <a href="/signup.html" class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">
                    🚀 Sign Up Now
                </a>
            </div>
        `;
        document.body.appendChild(connectionBar);
    }

    addAPIPageConnections() {
        // Add "Try Demo" and "Get API Key" buttons to API page
        const connectionBar = document.createElement('div');
        connectionBar.className = 'fixed bottom-4 left-1/2 transform -translate-x-1/2 z-50';
        connectionBar.innerHTML = `
            <div class="bg-white shadow-lg rounded-lg p-4 flex space-x-4 border border-slate-200">
                <a href="/demo-dashboard.html" class="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors">
                    🎯 Try Demo
                </a>
                <a href="/signup.html" class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">
                    🔑 Get API Key
                </a>
            </div>
        `;
        document.body.appendChild(connectionBar);
    }

    addUserGuideConnections() {
        // Add "Try Demo" and "Sign Up" buttons to user guide page
        const connectionBar = document.createElement('div');
        connectionBar.className = 'fixed bottom-4 left-1/2 transform -translate-x-1/2 z-50';
        connectionBar.innerHTML = `
            <div class="bg-white shadow-lg rounded-lg p-4 flex space-x-4 border border-slate-200">
                <a href="/demo-dashboard.html" class="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors">
                    🎯 Try Demo
                </a>
                <a href="/signup.html" class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">
                    🚀 Get Started
                </a>
            </div>
        `;
        document.body.appendChild(connectionBar);
    }

    logout() {
        localStorage.removeItem('authToken');
        localStorage.removeItem('userInfo');
        localStorage.removeItem('rememberLogin');
        window.location.href = '/';
    }

    // Add CSS styles
    addStyles() {
        const styles = document.createElement('style');
        styles.textContent = `
            .nav-link {
                color: #64748b;
                transition: color 0.2s;
                text-decoration: none;
                padding: 0.5rem 0;
                border-bottom: 2px solid transparent;
            }
            
            .nav-link:hover {
                color: #2563eb;
            }
            
            .nav-link.active {
                color: #2563eb;
                border-bottom-color: #2563eb;
                font-weight: 500;
            }
            
            .mobile-nav-link {
                display: block;
                padding: 0.75rem;
                color: #64748b;
                text-decoration: none;
                border-radius: 0.5rem;
                transition: all 0.2s;
            }
            
            .mobile-nav-link:hover {
                color: #2563eb;
                background-color: #f1f5f9;
            }
            
            .mobile-nav-link.active {
                color: #2563eb;
                background-color: #dbeafe;
                font-weight: 500;
            }
        `;
        document.head.appendChild(styles);
    }
}

// Initialize navigation when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.secNav = new SECNavigation();
    window.secNav.addStyles();
});

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SECNavigation;
}

