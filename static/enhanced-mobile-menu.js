// Enhanced Mobile Menu JavaScript for AlphaSec Newsletter
document.addEventListener('DOMContentLoaded', function() {
    // Enhanced mobile menu functionality with better touch support
    const mobileMenuButton = document.getElementById('mobile-menu-button');
    const mobileMenu = document.getElementById('mobile-menu');
    
    if (mobileMenuButton && mobileMenu) {
        // Add touch-friendly styling
        mobileMenuButton.style.minHeight = '44px';
        mobileMenuButton.style.minWidth = '44px';
        mobileMenuButton.style.display = 'flex';
        mobileMenuButton.style.alignItems = 'center';
        mobileMenuButton.style.justifyContent = 'center';
        mobileMenuButton.style.cursor = 'pointer';
        mobileMenuButton.style.userSelect = 'none';
        mobileMenuButton.style.webkitTapHighlightColor = 'transparent';
        
        // Toggle mobile menu with enhanced touch support
        function toggleMobileMenu(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const isHidden = mobileMenu.classList.contains('hidden');
            
            if (isHidden) {
                mobileMenu.classList.remove('hidden');
                mobileMenu.style.display = 'block';
                mobileMenuButton.setAttribute('aria-expanded', 'true');
                
                // Update button icon to X
                const icon = mobileMenuButton.querySelector('svg');
                if (icon) {
                    icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>';
                }
                
                // Add animation
                setTimeout(() => {
                    mobileMenu.style.opacity = '1';
                    mobileMenu.style.transform = 'translateY(0)';
                }, 10);
                
            } else {
                mobileMenu.style.opacity = '0';
                mobileMenu.style.transform = 'translateY(-10px)';
                mobileMenuButton.setAttribute('aria-expanded', 'false');
                
                // Update button icon to hamburger
                const icon = mobileMenuButton.querySelector('svg');
                if (icon) {
                    icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"></path>';
                }
                
                setTimeout(() => {
                    mobileMenu.classList.add('hidden');
                    mobileMenu.style.display = 'none';
                }, 200);
            }
        }
        
        // Add multiple event listeners for better compatibility
        mobileMenuButton.addEventListener('click', toggleMobileMenu);
        mobileMenuButton.addEventListener('touchstart', function(e) {
            e.preventDefault();
            toggleMobileMenu(e);
        }, { passive: false });
        
        // Initialize menu styling
        mobileMenu.style.transition = 'opacity 0.2s ease, transform 0.2s ease';
        mobileMenu.style.opacity = '0';
        mobileMenu.style.transform = 'translateY(-10px)';
        mobileMenuButton.setAttribute('aria-expanded', 'false');
        
        // Close mobile menu when clicking outside
        document.addEventListener('click', function(event) {
            if (!mobileMenuButton.contains(event.target) && !mobileMenu.contains(event.target)) {
                if (!mobileMenu.classList.contains('hidden')) {
                    mobileMenu.style.opacity = '0';
                    mobileMenu.style.transform = 'translateY(-10px)';
                    mobileMenuButton.setAttribute('aria-expanded', 'false');
                    
                    const icon = mobileMenuButton.querySelector('svg');
                    if (icon) {
                        icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"></path>';
                    }
                    
                    setTimeout(() => {
                        mobileMenu.classList.add('hidden');
                        mobileMenu.style.display = 'none';
                    }, 200);
                }
            }
        });
        
        // Close mobile menu when clicking on a link
        const mobileMenuLinks = mobileMenu.querySelectorAll('a, button');
        mobileMenuLinks.forEach(link => {
            link.addEventListener('click', function() {
                mobileMenu.style.opacity = '0';
                mobileMenu.style.transform = 'translateY(-10px)';
                mobileMenuButton.setAttribute('aria-expanded', 'false');
                
                const icon = mobileMenuButton.querySelector('svg');
                if (icon) {
                    icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"></path>';
                }
                
                setTimeout(() => {
                    mobileMenu.classList.add('hidden');
                    mobileMenu.style.display = 'none';
                }, 200);
            });
        });
    }
    
    // Enhanced touch support for all interactive elements
    const touchElements = document.querySelectorAll('button, a, .clickable');
    touchElements.forEach(element => {
        element.style.webkitTapHighlightColor = 'transparent';
        element.style.userSelect = 'none';
        
        // Add minimum touch target size
        const computedStyle = window.getComputedStyle(element);
        const height = parseInt(computedStyle.height);
        const width = parseInt(computedStyle.width);
        
        if (height < 44) {
            element.style.minHeight = '44px';
            element.style.display = 'flex';
            element.style.alignItems = 'center';
            element.style.justifyContent = 'center';
        }
        
        if (width < 44) {
            element.style.minWidth = '44px';
        }
    });
    
    // Newsletter signup functionality with touch support
    const newsletterForms = document.querySelectorAll('.newsletter-signup-form');
    newsletterForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const email = form.querySelector('input[type="email"]').value;
            
            if (email) {
                const button = form.querySelector('button');
                const originalText = button.textContent;
                button.textContent = 'Subscribed!';
                button.style.backgroundColor = '#10b981';
                
                setTimeout(() => {
                    button.textContent = originalText;
                    button.style.backgroundColor = '';
                    form.querySelector('input[type="email"]').value = '';
                }, 2000);
            }
        });
    });
    
    // Smooth scrolling for anchor links
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href').substring(1);
            const targetElement = document.getElementById(targetId);
            
            if (targetElement) {
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Enhanced button interactions
    const actionButtons = document.querySelectorAll('.btn-primary, .btn-secondary, .btn-gold, .btn-outline');
    actionButtons.forEach(button => {
        // Add touch feedback
        button.addEventListener('touchstart', function() {
            this.style.transform = 'scale(0.98)';
        }, { passive: true });
        
        button.addEventListener('touchend', function() {
            this.style.transform = 'scale(1)';
        }, { passive: true });
        
        button.addEventListener('click', function() {
            if (this.href && !this.href.includes('#')) {
                this.style.opacity = '0.75';
                this.style.pointerEvents = 'none';
                
                setTimeout(() => {
                    this.style.opacity = '1';
                    this.style.pointerEvents = 'auto';
                }, 1000);
            }
        });
    });
    
    // Plan card selection with touch support
    const planCards = document.querySelectorAll('.plan-card');
    planCards.forEach(card => {
        card.style.cursor = 'pointer';
        card.style.webkitTapHighlightColor = 'transparent';
        
        card.addEventListener('click', function() {
            planCards.forEach(c => c.classList.remove('ring-2', 'ring-alpha-navy'));
            this.classList.add('ring-2', 'ring-alpha-navy');
            
            const planName = this.querySelector('h3').textContent;
            const hiddenInput = document.querySelector('input[name="selected_plan"]');
            if (hiddenInput) {
                hiddenInput.value = planName;
            }
        });
        
        // Touch feedback
        card.addEventListener('touchstart', function() {
            this.style.transform = 'scale(0.98)';
        }, { passive: true });
        
        card.addEventListener('touchend', function() {
            this.style.transform = 'scale(1)';
        }, { passive: true });
    });
    
    // Insight category selection with touch support
    const insightItems = document.querySelectorAll('.insight-item');
    insightItems.forEach(item => {
        item.style.cursor = 'pointer';
        item.style.webkitTapHighlightColor = 'transparent';
        
        item.addEventListener('click', function() {
            this.classList.toggle('selected');
            const checkbox = this.querySelector('input[type="checkbox"]');
            if (checkbox) {
                checkbox.checked = !checkbox.checked;
            }
        });
        
        // Touch feedback
        item.addEventListener('touchstart', function() {
            this.style.transform = 'scale(0.98)';
        }, { passive: true });
        
        item.addEventListener('touchend', function() {
            this.style.transform = 'scale(1)';
        }, { passive: true });
    });
    
    // Form validation with better mobile UX
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.style.borderColor = '#ef4444';
                    field.style.boxShadow = '0 0 0 1px #ef4444';
                    
                    field.addEventListener('input', function() {
                        this.style.borderColor = '';
                        this.style.boxShadow = '';
                    }, { once: true });
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                
                // Show mobile-friendly error message
                let errorMsg = form.querySelector('.error-message');
                if (!errorMsg) {
                    errorMsg = document.createElement('div');
                    errorMsg.className = 'error-message text-red-600 text-sm mt-2 p-3 bg-red-50 rounded-lg border border-red-200';
                    errorMsg.textContent = 'Please fill in all required fields.';
                    form.appendChild(errorMsg);
                }
                
                setTimeout(() => {
                    if (errorMsg) errorMsg.remove();
                }, 5000);
            }
        });
    });
    
    // Mobile-optimized notification system
    window.showNotification = function(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `fixed top-4 left-4 right-4 z-50 p-4 rounded-lg shadow-lg transform transition-all duration-300 translate-y-full`;
        
        const bgColor = {
            'success': 'bg-green-500',
            'error': 'bg-red-500',
            'warning': 'bg-yellow-500',
            'info': 'bg-blue-500'
        }[type] || 'bg-blue-500';
        
        notification.classList.add(bgColor);
        notification.innerHTML = `
            <div class="flex items-center text-white">
                <span class="flex-1">${message}</span>
                <button class="ml-4 text-white hover:text-gray-200 min-w-[44px] min-h-[44px] flex items-center justify-center" onclick="this.parentElement.parentElement.remove()">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                    </svg>
                </button>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        // Animate in
        setTimeout(() => {
            notification.classList.remove('translate-y-full');
        }, 100);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            notification.classList.add('translate-y-full');
            setTimeout(() => notification.remove(), 300);
        }, 5000);
    };
    
    // Prevent zoom on double tap for iOS
    let lastTouchEnd = 0;
    document.addEventListener('touchend', function(event) {
        const now = (new Date()).getTime();
        if (now - lastTouchEnd <= 300) {
            event.preventDefault();
        }
        lastTouchEnd = now;
    }, false);
    
    // Add viewport meta tag if not present
    if (!document.querySelector('meta[name="viewport"]')) {
        const viewport = document.createElement('meta');
        viewport.name = 'viewport';
        viewport.content = 'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no';
        document.head.appendChild(viewport);
    }
});

