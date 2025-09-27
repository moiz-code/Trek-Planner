/**
 * Trek Planner 2025 - Interactive JavaScript Features
 * Enhanced user experience with real-time updates and animations
 */

// Global application state
const TrekPlannerApp = {
    isLoading: false,
    currentWeather: null,
    mlStatus: 'unknown',
    
    // Initialize the application
    init() {
        this.setupEventListeners();
        this.checkMLStatus();
        this.initializeAnimations();
        this.setupFormValidation();
        console.log('Trek Planner 2025 initialized');
    },
    
    // Set up global event listeners
    setupEventListeners() {
        // Navigation active state
        this.updateActiveNavigation();
        
        // Global form enhancements
        document.addEventListener('submit', this.handleFormSubmission.bind(this));
        
        // Real-time weather updates
        this.startWeatherUpdates();
        
        // Keyboard shortcuts
        document.addEventListener('keydown', this.handleKeyboardShortcuts.bind(this));
        
        // Scroll animations
        this.setupScrollAnimations();
        
        // Touch gestures for mobile
        this.setupTouchGestures();
    },
    
    // Update active navigation item
    updateActiveNavigation() {
        const currentPath = window.location.pathname;
        const navLinks = document.querySelectorAll('.nav-link');
        
        navLinks.forEach(link => {
            const href = link.getAttribute('href');
            if (href === currentPath) {
                link.classList.add('active');
            } else {
                link.classList.remove('active');
            }
        });
    },
    
    // Handle form submissions with enhanced UX
    handleFormSubmission(event) {
        const form = event.target;
        if (form.tagName === 'FORM' && !form.classList.contains('no-enhance')) {
            this.enhanceFormSubmission(form);
        }
    },
    
    // Enhance form submission with loading states
    enhanceFormSubmission(form) {
        const submitButton = form.querySelector('button[type="submit"]');
        if (submitButton) {
            const originalText = submitButton.innerHTML;
            submitButton.innerHTML = '<i class="bi bi-hourglass-split me-2"></i>Processing...';
            submitButton.disabled = true;
            
            // Re-enable after timeout (fallback)
            setTimeout(() => {
                if (submitButton.disabled) {
                    submitButton.innerHTML = originalText;
                    submitButton.disabled = false;
                }
            }, 10000);
        }
    },
    
    // Check ML service status
    async checkMLStatus() {
        try {
            const response = await fetch('/api/health');
            const data = await response.json();
            
            this.mlStatus = data.ml_available && data.ml_coordinator_ready ? 'ready' : 'limited';
            this.updateMLStatusIndicators();
        } catch (error) {
            this.mlStatus = 'offline';
            this.updateMLStatusIndicators();
        }
    },
    
    // Update ML status indicators throughout the app
    updateMLStatusIndicators() {
        const indicators = document.querySelectorAll('#ml-status, #aiStatus');
        indicators.forEach(indicator => {
            switch (this.mlStatus) {
                case 'ready':
                    indicator.innerHTML = '<i class="bi bi-cpu me-1"></i>AI Ready';
                    indicator.className = indicator.className.replace(/bg-\w+/, 'bg-success');
                    break;
                case 'limited':
                    indicator.innerHTML = '<i class="bi bi-exclamation-triangle me-1"></i>Limited Mode';
                    indicator.className = indicator.className.replace(/bg-\w+/, 'bg-warning');
                    break;
                case 'offline':
                    indicator.innerHTML = '<i class="bi bi-x-circle me-1"></i>AI Offline';
                    indicator.className = indicator.className.replace(/bg-\w+/, 'bg-danger');
                    break;
            }
        });
    },
    
    // Initialize scroll-based animations
    initializeAnimations() {
        // Intersection Observer for scroll animations
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };
        
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animate-in');
                }
            });
        }, observerOptions);
        
        // Observe elements for animation
        document.querySelectorAll('.stat-card, .feature-card, .step-card').forEach(el => {
            observer.observe(el);
        });
        
        // Counter animations for statistics
        this.animateCounters();
    },
    
    // Animate number counters
    animateCounters() {
        const counters = document.querySelectorAll('.stat-value');
        counters.forEach(counter => {
            const target = parseFloat(counter.textContent);
            if (!isNaN(target)) {
                this.animateCounter(counter, 0, target, 2000);
            }
        });
    },
    
    // Individual counter animation
    animateCounter(element, start, end, duration) {
        const startTime = performance.now();
        const isPercentage = element.textContent.includes('%');
        const isDecimal = element.textContent.includes('.');
        
        const update = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            const easeOutCubic = 1 - Math.pow(1 - progress, 3);
            const current = start + (end - start) * easeOutCubic;
            
            if (isPercentage) {
                element.textContent = current.toFixed(isDecimal ? 2 : 0) + '%';
            } else if (isDecimal) {
                element.textContent = current.toFixed(2);
            } else {
                element.textContent = Math.floor(current);
            }
            
            if (progress < 1) {
                requestAnimationFrame(update);
            }
        };
        
        requestAnimationFrame(update);
    },
    
    // Setup form validation
    setupFormValidation() {
        const forms = document.querySelectorAll('form');
        forms.forEach(form => {
            form.addEventListener('input', this.validateFormField.bind(this));
            form.addEventListener('blur', this.validateFormField.bind(this), true);
        });
    },
    
    // Validate individual form fields
    validateFormField(event) {
        const field = event.target;
        if (field.type === 'number') {
            this.validateNumberField(field);
        } else if (field.type === 'email') {
            this.validateEmailField(field);
        } else if (field.required) {
            this.validateRequiredField(field);
        }
    },
    
    // Validate number fields
    validateNumberField(field) {
        const value = parseFloat(field.value);
        const min = parseFloat(field.min);
        const max = parseFloat(field.max);
        
        field.classList.remove('is-valid', 'is-invalid');
        
        if (isNaN(value)) {
            this.setFieldError(field, 'Please enter a valid number');
        } else if (!isNaN(min) && value < min) {
            this.setFieldError(field, `Value must be at least ${min}`);
        } else if (!isNaN(max) && value > max) {
            this.setFieldError(field, `Value must be at most ${max}`);
        } else {
            this.setFieldValid(field);
        }
    },
    
    // Validate email fields
    validateEmailField(field) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        field.classList.remove('is-valid', 'is-invalid');
        
        if (field.value && !emailRegex.test(field.value)) {
            this.setFieldError(field, 'Please enter a valid email address');
        } else if (field.value) {
            this.setFieldValid(field);
        }
    },
    
    // Validate required fields
    validateRequiredField(field) {
        field.classList.remove('is-valid', 'is-invalid');
        
        if (!field.value.trim()) {
            this.setFieldError(field, 'This field is required');
        } else {
            this.setFieldValid(field);
        }
    },
    
    // Set field error state
    setFieldError(field, message) {
        field.classList.add('is-invalid');
        
        let feedback = field.parentNode.querySelector('.invalid-feedback');
        if (!feedback) {
            feedback = document.createElement('div');
            feedback.className = 'invalid-feedback';
            field.parentNode.appendChild(feedback);
        }
        feedback.textContent = message;
    },
    
    // Set field valid state
    setFieldValid(field) {
        field.classList.add('is-valid');
        const feedback = field.parentNode.querySelector('.invalid-feedback');
        if (feedback) {
            feedback.remove();
        }
    },
    
    // Handle keyboard shortcuts
    handleKeyboardShortcuts(event) {
        // Ctrl/Cmd + Enter to submit forms
        if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
            const activeForm = document.activeElement.closest('form');
            if (activeForm) {
                activeForm.dispatchEvent(new Event('submit'));
                event.preventDefault();
            }
        }
        
        // Escape to close modals/overlays
        if (event.key === 'Escape') {
            this.hideLoading();
            this.closeModals();
        }
    },
    
    // Setup scroll animations
    setupScrollAnimations() {
        let ticking = false;
        
        window.addEventListener('scroll', () => {
            if (!ticking) {
                requestAnimationFrame(() => {
                    this.handleScroll();
                    ticking = false;
                });
                ticking = true;
            }
        });
    },
    
    // Handle scroll events
    handleScroll() {
        const scrolled = window.pageYOffset;
        const navbar = document.querySelector('.navbar');
        
        // Update navbar background opacity
        if (navbar) {
            const opacity = Math.min(scrolled / 100, 1);
            navbar.style.background = `rgba(13, 110, 253, ${0.95 + opacity * 0.05})`;
        }
        
        // Parallax effect for hero section
        const hero = document.querySelector('.hero-section');
        if (hero && scrolled < hero.offsetHeight) {
            hero.style.transform = `translateY(${scrolled * 0.5}px)`;
        }
    },
    
    // Setup touch gestures for mobile
    setupTouchGestures() {
        let startX, startY;
        
        document.addEventListener('touchstart', (e) => {
            startX = e.touches[0].clientX;
            startY = e.touches[0].clientY;
        });
        
        document.addEventListener('touchend', (e) => {
            if (!startX || !startY) return;
            
            const endX = e.changedTouches[0].clientX;
            const endY = e.changedTouches[0].clientY;
            
            const deltaX = endX - startX;
            const deltaY = endY - startY;
            
            // Swipe gestures for navigation
            if (Math.abs(deltaX) > Math.abs(deltaY) && Math.abs(deltaX) > 100) {
                this.handleSwipeGesture(deltaX > 0 ? 'right' : 'left');
            }
            
            startX = startY = null;
        });
    },
    
    // Handle swipe gestures
    handleSwipeGesture(direction) {
        const pages = ['/', '/plan', '/weather', '/gear', '/nlp'];
        const currentPage = window.location.pathname;
        const currentIndex = pages.indexOf(currentPage);
        
        if (currentIndex === -1) return;
        
        let newIndex;
        if (direction === 'right' && currentIndex > 0) {
            newIndex = currentIndex - 1;
        } else if (direction === 'left' && currentIndex < pages.length - 1) {
            newIndex = currentIndex + 1;
        }
        
        if (newIndex !== undefined) {
            window.location.href = pages[newIndex];
        }
    },
    
    // Start periodic weather updates
    startWeatherUpdates() {
        this.updateCurrentWeather();
        setInterval(() => {
            this.updateCurrentWeather();
        }, 300000); // Update every 5 minutes
    },
    
    // Update current weather display
    updateCurrentWeather() {
        // Simulate weather data (in a real app, this would fetch from an API)
        const temperatures = [15, 18, 22, 25, 28, 24, 20];
        const temp = temperatures[Math.floor(Math.random() * temperatures.length)];
        
        const weatherElement = document.getElementById('current-temp');
        if (weatherElement) {
            weatherElement.textContent = `${temp}°`;
        }
        
        this.currentWeather = { temperature: temp };
    },
    
    // Close modals and overlays
    closeModals() {
        const modals = document.querySelectorAll('.modal.show');
        modals.forEach(modal => {
            const modalInstance = bootstrap.Modal.getInstance(modal);
            if (modalInstance) {
                modalInstance.hide();
            }
        });
    }
};

// Global utility functions
window.showLoading = function() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.style.display = 'flex';
        TrekPlannerApp.isLoading = true;
    }
};

window.hideLoading = function() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.style.display = 'none';
        TrekPlannerApp.isLoading = false;
    }
};

window.showSuccess = function(message) {
    showNotification(message, 'success');
};

window.showError = function(message) {
    showNotification(message, 'danger');
};

window.showWarning = function(message) {
    showNotification(message, 'warning');
};

window.showInfo = function(message) {
    showNotification(message, 'info');
};

function showNotification(message, type) {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = `
        top: 100px;
        right: 20px;
        z-index: 10000;
        min-width: 300px;
        animation: slideInRight 0.3s ease;
    `;
    
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Weather utility functions
window.getWeatherIcon = function(condition) {
    const icons = {
        sunny: 'bi-sun',
        rainy: 'bi-cloud-rain',
        cloudy: 'bi-cloud',
        windy: 'bi-wind',
        stormy: 'bi-cloud-lightning',
        foggy: 'bi-cloud-fog',
        snowy: 'bi-snow'
    };
    return icons[condition.toLowerCase()] || 'bi-cloud';
};

window.getTerrainIcon = function(terrain) {
    const icons = {
        rocky: 'bi-mountain',
        muddy: 'bi-water',
        forest: 'bi-tree',
        snowy: 'bi-snow',
        desert: 'bi-sun',
        coastal: 'bi-water'
    };
    return icons[terrain.toLowerCase()] || 'bi-geo-alt';
};

window.getDifficultyColor = function(difficulty) {
    const colors = {
        easy: 'success',
        moderate: 'warning',
        hard: 'danger'
    };
    return colors[difficulty.toLowerCase()] || 'secondary';
};

// Chart utilities
window.createProgressChart = function(elementId, percentage, color = '#0d6efd') {
    const element = document.getElementById(elementId);
    if (!element) return;
    
    const canvas = element.getContext('2d');
    const size = element.width;
    const centerX = size / 2;
    const centerY = size / 2;
    const radius = size / 2 - 10;
    
    // Clear canvas
    canvas.clearRect(0, 0, size, size);
    
    // Background circle
    canvas.beginPath();
    canvas.arc(centerX, centerY, radius, 0, 2 * Math.PI);
    canvas.strokeStyle = '#e9ecef';
    canvas.lineWidth = 8;
    canvas.stroke();
    
    // Progress arc
    const startAngle = -Math.PI / 2;
    const endAngle = startAngle + (2 * Math.PI * percentage / 100);
    
    canvas.beginPath();
    canvas.arc(centerX, centerY, radius, startAngle, endAngle);
    canvas.strokeStyle = color;
    canvas.lineWidth = 8;
    canvas.lineCap = 'round';
    canvas.stroke();
    
    // Text
    canvas.fillStyle = color;
    canvas.font = 'bold 24px Inter';
    canvas.textAlign = 'center';
    canvas.textBaseline = 'middle';
    canvas.fillText(`${Math.round(percentage)}%`, centerX, centerY);
};

// Form enhancement utilities
window.enhanceSelect = function(selectElement) {
    // Add search functionality to select elements
    const wrapper = document.createElement('div');
    wrapper.className = 'enhanced-select';
    selectElement.parentNode.insertBefore(wrapper, selectElement);
    wrapper.appendChild(selectElement);
    
    selectElement.addEventListener('focus', () => {
        wrapper.classList.add('focused');
    });
    
    selectElement.addEventListener('blur', () => {
        wrapper.classList.remove('focused');
    });
};

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    TrekPlannerApp.init();
});

// Add CSS for animations
const animationStyles = `
<style>
@keyframes slideInRight {
    from {
        transform: translateX(100%);
        opacity: 0;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}

.animate-in {
    animation: fadeInUp 0.6s ease forwards;
}

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.enhanced-select {
    position: relative;
}

.enhanced-select.focused::after {
    content: '';
    position: absolute;
    bottom: -2px;
    left: 0;
    right: 0;
    height: 2px;
    background: var(--primary-color);
    animation: expandWidth 0.3s ease;
}

@keyframes expandWidth {
    from { width: 0; }
    to { width: 100%; }
}
</style>
`;

document.head.insertAdjacentHTML('beforeend', animationStyles);