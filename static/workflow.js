// SEC Newsletter Pro Workflow Management
// This script manages the complete user workflow and feature connections

class SECWorkflow {
    constructor() {
        this.currentPage = this.getCurrentPage();
        this.userState = this.getUserState();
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
        return 'home';
    }

    getUserState() {
        const authToken = localStorage.getItem('authToken');
        const userInfo = localStorage.getItem('userInfo');
        const preRegEmail = localStorage.getItem('preRegistrationEmail');
        
        return {
            isAuthenticated: !!authToken,
            userInfo: userInfo ? JSON.parse(userInfo) : null,
            preRegistrationEmail: preRegEmail,
            hasTriedDemo: localStorage.getItem('hasTriedDemo') === 'true',
            lastVisitedPage: localStorage.getItem('lastVisitedPage'),
            userJourney: JSON.parse(localStorage.getItem('userJourney') || '[]')
        };
    }

    init() {
        this.trackUserJourney();
        this.addWorkflowConnections();
        this.addSmartRecommendations();
        this.addProgressTracking();
        this.addContextualHelp();
    }

    trackUserJourney() {
        // Track user's journey through the platform
        const journey = this.userState.userJourney;
        const currentStep = {
            page: this.currentPage,
            timestamp: Date.now(),
            authenticated: this.userState.isAuthenticated
        };

        journey.push(currentStep);
        
        // Keep only last 10 steps
        if (journey.length > 10) {
            journey.shift();
        }

        localStorage.setItem('userJourney', JSON.stringify(journey));
        localStorage.setItem('lastVisitedPage', this.currentPage);
    }

    addWorkflowConnections() {
        switch (this.currentPage) {
            case 'home':
                this.addHomeWorkflow();
                break;
            case 'features':
                this.addFeaturesWorkflow();
                break;
            case 'pricing':
                this.addPricingWorkflow();
                break;
            case 'api':
                this.addAPIWorkflow();
                break;
            case 'user-guide':
                this.addUserGuideWorkflow();
                break;
            case 'login':
                this.addLoginWorkflow();
                break;
            case 'signup':
                this.addSignupWorkflow();
                break;
            case 'demo-dashboard':
                this.addDemoWorkflow();
                break;
        }
    }

    addHomeWorkflow() {
        // Add workflow connections to home page
        this.addEmailCaptureEnhancement();
        this.addFeatureDiscoveryFlow();
    }

    addEmailCaptureEnhancement() {
        // Enhance email capture with workflow integration
        const emailForm = document.querySelector('form');
        if (emailForm) {
            emailForm.addEventListener('submit', (e) => {
                const email = emailForm.querySelector('input[type="email"]').value;
                if (email) {
                    localStorage.setItem('preRegistrationEmail', email);
                    
                    // Show workflow options after email capture
                    setTimeout(() => {
                        this.showWorkflowOptions();
                    }, 2000);
                }
            });
        }
    }

    showWorkflowOptions() {
        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
        modal.innerHTML = `
            <div class="bg-white rounded-lg p-8 max-w-md mx-4">
                <h3 class="text-xl font-bold text-slate-900 mb-4">What would you like to do next?</h3>
                <div class="space-y-3">
                    <button onclick="secWorkflow.navigateToDemo()" class="w-full bg-green-600 text-white px-4 py-3 rounded-lg hover:bg-green-700 transition-colors flex items-center justify-center space-x-2">
                        <span>🎯</span>
                        <span>Try the Demo Dashboard</span>
                    </button>
                    <button onclick="secWorkflow.navigateToSignup()" class="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition-colors flex items-center justify-center space-x-2">
                        <span>🚀</span>
                        <span>Create Account Now</span>
                    </button>
                    <button onclick="secWorkflow.navigateToFeatures()" class="w-full bg-slate-200 text-slate-700 px-4 py-3 rounded-lg hover:bg-slate-300 transition-colors flex items-center justify-center space-x-2">
                        <span>📋</span>
                        <span>Learn About Features</span>
                    </button>
                    <button onclick="secWorkflow.closeModal()" class="w-full text-slate-600 hover:text-slate-800 transition-colors">
                        Maybe later
                    </button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
        this.currentModal = modal;
    }

    addFeaturesWorkflow() {
        // Add feature-specific workflow connections
        this.addFeatureInteractivity();
        this.addFeatureToActionFlow();
    }

    addFeatureInteractivity() {
        // Make features interactive with demo connections
        const featureCards = document.querySelectorAll('.feature-card, [class*="feature"]');
        featureCards.forEach(card => {
            card.addEventListener('click', () => {
                this.showFeatureDemo(card);
            });
        });
    }

    showFeatureDemo(featureElement) {
        const featureName = featureElement.textContent || 'Feature';
        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
        modal.innerHTML = `
            <div class="bg-white rounded-lg p-8 max-w-lg mx-4">
                <h3 class="text-xl font-bold text-slate-900 mb-4">Experience This Feature</h3>
                <p class="text-slate-600 mb-6">See how "${featureName}" works in our interactive demo dashboard.</p>
                <div class="space-y-3">
                    <button onclick="secWorkflow.navigateToDemo()" class="w-full bg-green-600 text-white px-4 py-3 rounded-lg hover:bg-green-700 transition-colors">
                        🎯 Try Interactive Demo
                    </button>
                    <button onclick="secWorkflow.navigateToSignup()" class="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition-colors">
                        🚀 Sign Up to Use This Feature
                    </button>
                    <button onclick="secWorkflow.closeModal()" class="w-full text-slate-600 hover:text-slate-800 transition-colors">
                        Close
                    </button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
        this.currentModal = modal;
    }

    addPricingWorkflow() {
        // Add pricing-specific workflow
        this.addPlanComparison();
        this.addPlanSelection();
    }

    addPlanComparison() {
        // Add interactive plan comparison
        const planCards = document.querySelectorAll('.plan-card, [class*="plan"], [class*="pricing"]');
        planCards.forEach(card => {
            const button = card.querySelector('button, .cta-button');
            if (button) {
                button.addEventListener('click', (e) => {
                    e.preventDefault();
                    this.showPlanSelection(card);
                });
            }
        });
    }

    showPlanSelection(planElement) {
        const planName = planElement.querySelector('h3, .plan-name')?.textContent || 'Plan';
        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
        modal.innerHTML = `
            <div class="bg-white rounded-lg p-8 max-w-lg mx-4">
                <h3 class="text-xl font-bold text-slate-900 mb-4">Get Started with ${planName}</h3>
                <p class="text-slate-600 mb-6">Ready to experience the power of AI-driven SEC insights?</p>
                <div class="space-y-3">
                    <button onclick="secWorkflow.navigateToDemo()" class="w-full bg-green-600 text-white px-4 py-3 rounded-lg hover:bg-green-700 transition-colors">
                        🎯 Try Demo First
                    </button>
                    <button onclick="secWorkflow.navigateToSignupWithPlan('${planName}')" class="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition-colors">
                        🚀 Sign Up for ${planName}
                    </button>
                    <button onclick="secWorkflow.closeModal()" class="w-full text-slate-600 hover:text-slate-800 transition-colors">
                        Compare Plans
                    </button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
        this.currentModal = modal;
    }

    addAPIWorkflow() {
        // Add API-specific workflow
        this.addAPIKeyGeneration();
        this.addCodeExamples();
    }

    addAPIKeyGeneration() {
        // Add API key generation workflow
        const apiButtons = document.querySelectorAll('button');
        apiButtons.forEach(button => {
            if (button.textContent.includes('API') || button.textContent.includes('Get Started')) {
                button.addEventListener('click', () => {
                    this.showAPIKeyFlow();
                });
            }
        });
    }

    showAPIKeyFlow() {
        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
        modal.innerHTML = `
            <div class="bg-white rounded-lg p-8 max-w-lg mx-4">
                <h3 class="text-xl font-bold text-slate-900 mb-4">Get Your API Key</h3>
                <p class="text-slate-600 mb-6">To access our API, you'll need to create an account and choose a plan that includes API access.</p>
                <div class="space-y-3">
                    <button onclick="secWorkflow.navigateToDemo()" class="w-full bg-green-600 text-white px-4 py-3 rounded-lg hover:bg-green-700 transition-colors">
                        🎯 Try API in Demo
                    </button>
                    <button onclick="secWorkflow.navigateToSignup()" class="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition-colors">
                        🚀 Sign Up for API Access
                    </button>
                    <button onclick="secWorkflow.navigateToPricing()" class="w-full bg-slate-200 text-slate-700 px-4 py-3 rounded-lg hover:bg-slate-300 transition-colors">
                        💰 View API Pricing
                    </button>
                    <button onclick="secWorkflow.closeModal()" class="w-full text-slate-600 hover:text-slate-800 transition-colors">
                        Close
                    </button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
        this.currentModal = modal;
    }

    addDemoWorkflow() {
        // Add demo-specific workflow
        this.addDemoGuidance();
        this.addDemoToSignupFlow();
        this.trackDemoUsage();
    }

    addDemoGuidance() {
        // Add guided tour for demo users
        if (!localStorage.getItem('demoTourCompleted')) {
            setTimeout(() => {
                this.showDemoTour();
            }, 2000);
        }
    }

    showDemoTour() {
        const tour = document.createElement('div');
        tour.className = 'fixed top-20 right-4 bg-blue-600 text-white p-4 rounded-lg shadow-lg z-50 max-w-sm';
        tour.innerHTML = `
            <div class="flex items-start space-x-3">
                <span class="text-2xl">🎯</span>
                <div>
                    <h4 class="font-semibold mb-2">Welcome to the Demo!</h4>
                    <p class="text-sm text-blue-100 mb-3">Explore all features using the navigation menu. Try clicking on different sections to see the full platform capabilities.</p>
                    <div class="flex space-x-2">
                        <button onclick="secWorkflow.completeDemoTour()" class="bg-white text-blue-600 px-3 py-1 rounded text-sm hover:bg-blue-50 transition-colors">
                            Got it!
                        </button>
                        <button onclick="secWorkflow.navigateToSignup()" class="bg-blue-700 text-white px-3 py-1 rounded text-sm hover:bg-blue-800 transition-colors">
                            Sign Up Now
                        </button>
                    </div>
                </div>
            </div>
        `;
        document.body.appendChild(tour);
        this.currentTour = tour;
    }

    addSmartRecommendations() {
        // Add smart recommendations based on user behavior
        const journey = this.userState.userJourney;
        if (journey.length >= 3) {
            this.showSmartRecommendations(journey);
        }
    }

    showSmartRecommendations(journey) {
        const lastPages = journey.slice(-3).map(step => step.page);
        let recommendation = null;

        // Smart recommendation logic
        if (lastPages.includes('features') && lastPages.includes('pricing') && !this.userState.isAuthenticated) {
            recommendation = {
                title: "Ready to get started?",
                message: "You've explored our features and pricing. Try our demo or create an account!",
                actions: [
                    { text: "🎯 Try Demo", action: "navigateToDemo" },
                    { text: "🚀 Sign Up", action: "navigateToSignup" }
                ]
            };
        } else if (lastPages.filter(page => page === 'demo-dashboard').length >= 2) {
            recommendation = {
                title: "Loving the demo?",
                message: "Create an account to access all features and start monitoring your companies!",
                actions: [
                    { text: "🚀 Create Account", action: "navigateToSignup" },
                    { text: "💰 View Pricing", action: "navigateToPricing" }
                ]
            };
        }

        if (recommendation) {
            this.showRecommendationBanner(recommendation);
        }
    }

    showRecommendationBanner(recommendation) {
        const banner = document.createElement('div');
        banner.className = 'fixed bottom-4 left-4 right-4 bg-gradient-to-r from-blue-600 to-purple-600 text-white p-4 rounded-lg shadow-lg z-50 max-w-md mx-auto';
        banner.innerHTML = `
            <div class="flex items-start justify-between">
                <div class="flex-1">
                    <h4 class="font-semibold mb-1">${recommendation.title}</h4>
                    <p class="text-sm text-blue-100 mb-3">${recommendation.message}</p>
                    <div class="flex space-x-2">
                        ${recommendation.actions.map(action => 
                            `<button onclick="secWorkflow.${action.action}()" class="bg-white text-blue-600 px-3 py-1 rounded text-sm hover:bg-blue-50 transition-colors">
                                ${action.text}
                            </button>`
                        ).join('')}
                    </div>
                </div>
                <button onclick="secWorkflow.closeRecommendation()" class="text-blue-200 hover:text-white ml-2">
                    ✕
                </button>
            </div>
        `;
        document.body.appendChild(banner);
        this.currentRecommendation = banner;

        // Auto-hide after 10 seconds
        setTimeout(() => {
            if (this.currentRecommendation) {
                this.closeRecommendation();
            }
        }, 10000);
    }

    addProgressTracking() {
        // Track user progress through the platform
        const progress = this.calculateUserProgress();
        if (progress > 0 && progress < 100) {
            this.showProgressIndicator(progress);
        }
    }

    calculateUserProgress() {
        const journey = this.userState.userJourney;
        const milestones = ['home', 'features', 'pricing', 'demo-dashboard', 'signup'];
        const completedMilestones = new Set(journey.map(step => step.page));
        
        let progress = 0;
        milestones.forEach(milestone => {
            if (completedMilestones.has(milestone)) {
                progress += 20;
            }
        });

        if (this.userState.isAuthenticated) {
            progress = 100;
        }

        return progress;
    }

    showProgressIndicator(progress) {
        const indicator = document.createElement('div');
        indicator.className = 'fixed top-4 left-1/2 transform -translate-x-1/2 bg-white shadow-lg rounded-lg p-3 z-50 border border-slate-200';
        indicator.innerHTML = `
            <div class="flex items-center space-x-3">
                <span class="text-sm font-medium text-slate-700">Platform Discovery</span>
                <div class="w-24 bg-slate-200 rounded-full h-2">
                    <div class="bg-blue-600 h-2 rounded-full transition-all duration-500" style="width: ${progress}%"></div>
                </div>
                <span class="text-sm text-slate-600">${progress}%</span>
            </div>
        `;
        document.body.appendChild(indicator);

        // Auto-hide after 5 seconds
        setTimeout(() => {
            indicator.remove();
        }, 5000);
    }

    addContextualHelp() {
        // Add contextual help based on current page
        const helpButton = document.createElement('button');
        helpButton.className = 'fixed bottom-4 left-4 bg-blue-600 text-white w-12 h-12 rounded-full shadow-lg hover:bg-blue-700 transition-colors z-50 flex items-center justify-center';
        helpButton.innerHTML = '❓';
        helpButton.onclick = () => this.showContextualHelp();
        document.body.appendChild(helpButton);
    }

    showContextualHelp() {
        const helpContent = this.getContextualHelpContent();
        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
        modal.innerHTML = `
            <div class="bg-white rounded-lg p-8 max-w-lg mx-4">
                <h3 class="text-xl font-bold text-slate-900 mb-4">Need Help?</h3>
                <div class="text-slate-600 mb-6">${helpContent}</div>
                <div class="space-y-3">
                    <button onclick="secWorkflow.navigateToUserGuide()" class="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition-colors">
                        📖 View User Guide
                    </button>
                    <button onclick="secWorkflow.navigateToHelp()" class="w-full bg-slate-200 text-slate-700 px-4 py-3 rounded-lg hover:bg-slate-300 transition-colors">
                        🆘 Help Center
                    </button>
                    <button onclick="secWorkflow.closeModal()" class="w-full text-slate-600 hover:text-slate-800 transition-colors">
                        Close
                    </button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
        this.currentModal = modal;
    }

    getContextualHelpContent() {
        const helpContent = {
            'home': 'Welcome! Start by entering your email to get early access, or explore our features and pricing.',
            'features': 'Learn about our AI-powered SEC filing analysis features. Click any feature to see it in action.',
            'pricing': 'Choose the plan that fits your needs. All plans include core features with different limits.',
            'api': 'Our API provides programmatic access to SEC filing data and AI insights. Sign up to get your API key.',
            'user-guide': 'Comprehensive documentation to help you get the most out of SEC Newsletter Pro.',
            'login': 'Sign in to access your dashboard and manage your SEC monitoring preferences.',
            'signup': 'Create your account to start monitoring SEC filings with AI-powered insights.',
            'demo-dashboard': 'This is a fully functional demo. Explore all features to see how the platform works.'
        };

        return helpContent[this.currentPage] || 'Navigate through the platform to discover all features and capabilities.';
    }

    // Navigation methods
    navigateToDemo() {
        localStorage.setItem('hasTriedDemo', 'true');
        window.location.href = '/demo-dashboard.html';
    }

    navigateToSignup() {
        const email = this.userState.preRegistrationEmail;
        const url = email ? `/signup.html?email=${encodeURIComponent(email)}` : '/signup.html';
        window.location.href = url;
    }

    navigateToSignupWithPlan(plan) {
        const email = this.userState.preRegistrationEmail;
        let url = `/signup.html?plan=${encodeURIComponent(plan)}`;
        if (email) {
            url += `&email=${encodeURIComponent(email)}`;
        }
        window.location.href = url;
    }

    navigateToFeatures() {
        window.location.href = '/features.html';
    }

    navigateToPricing() {
        window.location.href = '/pricing.html';
    }

    navigateToUserGuide() {
        window.location.href = '/user-guide.html';
    }

    navigateToHelp() {
        window.location.href = '/help-center.html';
    }

    // Utility methods
    closeModal() {
        if (this.currentModal) {
            this.currentModal.remove();
            this.currentModal = null;
        }
    }

    closeRecommendation() {
        if (this.currentRecommendation) {
            this.currentRecommendation.remove();
            this.currentRecommendation = null;
        }
    }

    completeDemoTour() {
        localStorage.setItem('demoTourCompleted', 'true');
        if (this.currentTour) {
            this.currentTour.remove();
            this.currentTour = null;
        }
    }

    trackDemoUsage() {
        if (this.currentPage === 'demo-dashboard') {
            const demoSessions = parseInt(localStorage.getItem('demoSessions') || '0') + 1;
            localStorage.setItem('demoSessions', demoSessions.toString());
            
            // Show signup prompt after multiple demo sessions
            if (demoSessions >= 3 && !this.userState.isAuthenticated) {
                setTimeout(() => {
                    this.showSignupPrompt();
                }, 30000); // After 30 seconds
            }
        }
    }

    showSignupPrompt() {
        const prompt = document.createElement('div');
        prompt.className = 'fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 bg-white shadow-xl rounded-lg p-8 z-50 border border-slate-200 max-w-md mx-4';
        prompt.innerHTML = `
            <div class="text-center">
                <div class="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                    <span class="text-2xl">🚀</span>
                </div>
                <h3 class="text-xl font-bold text-slate-900 mb-2">Ready to unlock the full experience?</h3>
                <p class="text-slate-600 mb-6">You've explored the demo extensively. Create an account to start monitoring your own companies and receive real alerts!</p>
                <div class="space-y-3">
                    <button onclick="secWorkflow.navigateToSignup()" class="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition-colors">
                        🚀 Create My Account
                    </button>
                    <button onclick="secWorkflow.navigateToPricing()" class="w-full bg-slate-200 text-slate-700 px-4 py-3 rounded-lg hover:bg-slate-300 transition-colors">
                        💰 View Pricing First
                    </button>
                    <button onclick="secWorkflow.closeModal()" class="w-full text-slate-600 hover:text-slate-800 transition-colors">
                        Continue Demo
                    </button>
                </div>
            </div>
        `;
        document.body.appendChild(prompt);
        this.currentModal = prompt;
    }
}

// Initialize workflow when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.secWorkflow = new SECWorkflow();
});

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SECWorkflow;
}

