/**
 * Authentication Page Script
 * Gère le login et signup avec onglets
 */

document.addEventListener('DOMContentLoaded', () => {
    // Check if user is already logged in
    if (SessionManager.isAuthenticated()) {
        redirectToApp();
        return;
    }

    initTabs();
    initLoginForm();
    initSignupForm();
    initPasswordToggle();
    initForgotPassword();
    setupEventDelegation();
});

/**
 * Tab Navigation
 */
function initTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            
            const tabName = btn.dataset.tab;
            
            // Remove active from all
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            // Add active to clicked
            btn.classList.add('active');
            document.getElementById(`${tabName}-tab`).classList.add('active');
        });
    });
}

/**
 * Login Form Handler
 */
function initLoginForm() {
    const form = document.getElementById('login-form');
    
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const email = document.getElementById('login-email').value;
        const password = document.getElementById('login-password').value;
        
        // Clear previous errors
        clearErrors(['login-email', 'login-password', 'login']);
        
        // Validation
        if (!email) {
            showFieldError('login-email', 'Email ou nom d\'utilisateur requis');
            return;
        }
        
        if (!password) {
            showFieldError('login-password', 'Mot de passe requis');
            return;
        }
        
        // Disable submit button
        const submitBtn = form.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        submitBtn.querySelector('.btn-text').textContent = 'Connexion...';
        
        try {
            const response = await APIClient.login(email, password);
            
            if (response.success) {
                // Store user data
                SessionManager.setCurrentUser(response.user);
                
                // Show success message
                showSuccess('Connexion réussie! Redirection...');
                
                // Redirect after delay
                setTimeout(() => {
                    redirectToApp();
                }, 500);
            } else {
                showFieldError('login', response.message || 'Erreur de connexion');
            }
        } catch (error) {
            console.error('[ERROR] Erreur login:', error.message, error);
            const errorMsg = error.message || 'Erreur de connexion';
            showFieldError('login', errorMsg);
        } finally {
            submitBtn.disabled = false;
            submitBtn.querySelector('.btn-text').textContent = 'Se connecter';
        }
    });
}

/**
 * Signup Form Handler
 */
function initSignupForm() {
    const form = document.getElementById('signup-form');
    const passwordInput = document.getElementById('signup-password');
    const passwordConfirmInput = document.getElementById('signup-password-confirm');
    
    // Form submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Clear previous errors
        clearErrors([
            'signup-email',
            'signup-email-confirm',
            'signup-password',
            'signup-password-confirm',
            'signup-username',
            'signup-last-name',
            'signup-first-name',
            'signup-phone',
            'signup-postcode',
            'signup-town',
            'signup-country',
            'signup-address',
            'terms',
            'signup'
        ]);
        
        // Collect form data - Login Section
        const email = document.getElementById('signup-email').value.trim();
        const emailConfirm = document.getElementById('signup-email-confirm').value.trim();
        
        // Collect form data - Password Section
        const password = passwordInput.value;
        const passwordConfirm = passwordConfirmInput.value;
        
        // Collect form data - Personal Details Section
        const title = document.querySelector('input[name="title"]:checked')?.value;
        const firstName = document.getElementById('signup-first-name').value.trim();
        const lastName = document.getElementById('signup-last-name').value.trim();
        const username = document.getElementById('signup-username').value.trim();
        const birthDay = document.getElementById('birth-day').value;
        const birthMonth = document.getElementById('birth-month').value;
        const birthYear = document.getElementById('birth-year').value;
        
        // Collect form data - Main Address Section
        const address = document.getElementById('signup-address').value.trim();
        const address2 = document.getElementById('signup-address2').value.trim();
        const postcode = document.getElementById('signup-postcode').value.trim();
        const town = document.getElementById('signup-town').value.trim();
        const country = document.getElementById('signup-country').value;
        const phone = document.getElementById('signup-phone').value.trim();
        
        // Collect form data - Authorization Section
        const emailNewsletter = document.querySelector('input[name="email_newsletter"]:checked')?.value;
        const smsNewsletter = document.querySelector('input[name="sms_newsletter"]:checked')?.value;
        const termsAccepted = document.getElementById('terms').checked;
        
        // Validation
        let hasErrors = false;
        
        // Validate Login Section
        if (!email) {
            showFieldError('signup-email', 'Email requis');
            hasErrors = true;
        } else if (!FormValidator.validateEmail(email)) {
            showFieldError('signup-email', 'Email invalide');
            hasErrors = true;
        }
        
        if (!emailConfirm) {
            showFieldError('signup-email-confirm', 'Confirmation d\'email requise');
            hasErrors = true;
        } else if (email !== emailConfirm) {
            showFieldError('signup-email-confirm', 'Les emails ne correspondent pas');
            hasErrors = true;
        }
        
        // Validate Password Section
        if (!password) {
            showFieldError('signup-password', 'Mot de passe requis');
            hasErrors = true;
        } else if (!FormValidator.validatePassword(password)) {
            showFieldError('signup-password', 'Mot de passe invalide (8+ caractères, majuscule, minuscule, chiffre)');
            hasErrors = true;
        }
        
        if (password !== passwordConfirm) {
            showFieldError('signup-password-confirm', 'Les mots de passe ne correspondent pas');
            hasErrors = true;
        }
        
        // Validate Personal Details Section
        if (!title) {
            showFieldError('signup', 'Veuillez sélectionner un titre');
            hasErrors = true;
        }
        
        if (!firstName) {
            showFieldError('signup-first-name', 'First name required');
            hasErrors = true;
        }
        
        if (!lastName) {
            showFieldError('signup-last-name', 'Last name required');
            hasErrors = true;
        }
        
        if (!username) {
            showFieldError('signup-username', 'Nom d\'utilisateur requis');
            hasErrors = true;
        } else if (!FormValidator.validateUsername(username)) {
            showFieldError('signup-username', 'Nom d\'utilisateur invalide (3+ caractères)');
            hasErrors = true;
        }
        
        // Validate Main Address Section
        if (!address) {
            showFieldError('signup-address', 'Adresse requise');
            hasErrors = true;
        }
        
        if (!postcode) {
            showFieldError('signup-postcode', 'Code postal requis');
            hasErrors = true;
        }
        
        if (!town) {
            showFieldError('signup-town', 'Ville requise');
            hasErrors = true;
        }
        
        if (!country) {
            showFieldError('signup-country', 'Pays requis');
            hasErrors = true;
        }
        
        if (!phone) {
            showFieldError('signup-phone', 'Numéro de téléphone requis');
            hasErrors = true;
        } else if (!FormValidator.validatePhone(phone)) {
            showFieldError('signup-phone', 'Numéro de téléphone invalide');
            hasErrors = true;
        }
        
        // Validate Authorization Section
        if (!emailNewsletter) {
            showFieldError('signup', 'Veuillez sélectionner votre préférence pour les emails');
            hasErrors = true;
        }
        
        if (!smsNewsletter) {
            showFieldError('signup', 'Veuillez sélectionner votre préférence pour les SMS');
            hasErrors = true;
        }
        
        if (!termsAccepted) {
            showFieldError('terms', 'Vous devez accepter la politique de confidentialité');
            hasErrors = true;
        }
        
        if (hasErrors) return;
        
        // Disable submit button
        const submitBtn = form.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        submitBtn.querySelector('.btn-text').textContent = 'Création du compte...';
        
        try {
            // Construct date of birth if all parts are provided
            let dateOfBirth = null;
            if (birthDay && birthMonth && birthYear) {
                dateOfBirth = `${birthYear}-${birthMonth}-${birthDay}`;
            }
            
            const response = await APIClient.register({
                username,
                email,
                password,
                nom: lastName,  // Surname → nom
                prenom: firstName,  // Given name → prenom
                title,
                date_of_birth: dateOfBirth,
                address,
                address2: address2 || null,
                postcode,
                town,
                country,
                phone,
                email_newsletter: emailNewsletter === 'accept',
                sms_newsletter: smsNewsletter === 'accept'
            });
            
            if (response.success) {
                showSuccess('Inscription réussie! Vous pouvez maintenant vous connecter.');
                
                // Clear and switch to login tab
                form.reset();
                document.querySelector('[data-tab="login"]').click();
                
                // Focus login email field
                setTimeout(() => {
                    document.getElementById('login-email').focus();
                }, 300);
            }
        } catch (error) {
            showFieldError('signup', error.message || 'Erreur lors de l\'inscription');
            console.error('Signup error:', error);
        } finally {
            submitBtn.disabled = false;
            submitBtn.querySelector('.btn-text').textContent = 'Créer un compte';
        }
    });
}

/**
 * Password Toggle Visibility
 */
function initPasswordToggle() {
    const toggleBtns = document.querySelectorAll('.toggle-password');
    
    toggleBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            
            const targetId = btn.dataset.target;
            const input = document.getElementById(targetId);
            
            if (input.type === 'password') {
                input.type = 'text';
                btn.textContent = '[MASQUER]';
            } else {
                input.type = 'password';
                btn.textContent = '[AFFICHER]';
            }
        });
    });
}

/**
 * Password Strength Indicator
 */
function updatePasswordStrength() {
    const passwordInput = document.getElementById('signup-password');
    const strengthBar = document.querySelector('.strength-bar');
    const strengthText = document.querySelector('.strength-text');
    
    const password = passwordInput.value;
    const strength = FormValidator.getPasswordStrength(password);
    
    const strengthConfig = {
        'weak': {
            width: '33%',
            color: '#e74c3c',
            text: 'Mot de passe faible'
        },
        'medium': {
            width: '66%',
            color: '#f39c12',
            text: 'Mot de passe moyen'
        },
        'strong': {
            width: '100%',
            color: '#27ae60',
            text: 'Mot de passe fort'
        }
    };
    
    const config = strengthConfig[strength];
    strengthBar.style.background = `linear-gradient(to right, ${config.color} ${config.width}, #ddd ${config.width})`;
    strengthText.textContent = config.text;
}

/**
 * Password Requirements Checker
 */
function updatePasswordRequirements() {
    const passwordInput = document.getElementById('signup-password');
    const password = passwordInput.value;
    const requirements = FormValidator.checkPasswordRequirements(password);
    
    // Update requirement indicators
    const reqIds = {
        'req-length': requirements.length,
        'req-upper': requirements.uppercase,
        'req-lower': requirements.lowercase,
        'req-digit': requirements.digits,
        'req-special': requirements.special
    };
    
    Object.entries(reqIds).forEach(([id, met]) => {
        const el = document.getElementById(id);
        if (met) {
            el.classList.add('met');
            el.textContent = el.textContent.replace('[INVALIDE]', '[VALIDE]');
        } else {
            el.classList.remove('met');
            el.textContent = el.textContent.replace('[VALIDE]', '[INVALIDE]');
        }
    });
}

/**
 * Show field error
 */
function showFieldError(fieldId, message) {
    const errorEl = document.getElementById(`${fieldId}-error`);
    if (errorEl) {
        errorEl.textContent = message;
        errorEl.classList.add('show');
    }
}

/**
 * Clear errors for multiple fields
 */
function clearErrors(fieldIds) {
    fieldIds.forEach(fieldId => {
        const errorEl = document.getElementById(`${fieldId}-error`);
        if (errorEl) {
            errorEl.textContent = '';
            errorEl.classList.remove('show');
        }
    });
}

/**
 * Setup Event Delegation
 */
function setupEventDelegation() {
    // Close notification on close button
    const notificationClose = document.querySelector('.notification-close');
    if (notificationClose) {
        notificationClose.addEventListener('click', () => {
            document.getElementById('notification-toast').classList.add('hidden');
        });
    }
    
    // Remove error messages when user types
    document.querySelectorAll('.form-group input, .form-group textarea, .form-group select').forEach(input => {
        input.addEventListener('input', () => {
            const errorEl = input.parentElement.querySelector('.error-msg');
            if (errorEl) {
                errorEl.classList.remove('show');
            }
        });
    });
}

/**
 * Forgot Password Modal
 */
function initForgotPassword() {
    console.log('[INIT] Initialisation initForgotPassword()');
    
    const modal = document.getElementById('forgot-password-modal');
    const forgotLink = document.querySelector('.forgot-password');
    const modalClose = document.querySelector('.modal-close');
    const forgotForm = document.getElementById('forgot-form');
    const resetForm = document.getElementById('reset-form');
    const backToLoginBtn = document.getElementById('back-to-login');
    
    console.log('[OK] Modal:', modal);
    console.log('[OK] Forgot link:', forgotLink);
    console.log('[OK] Forgot form:', forgotForm);
    console.log('[OK] Reset form:', resetForm);
    
    // Open modal
    forgotLink?.addEventListener('click', (e) => {
        e.preventDefault();
        console.log('[INFO] Lien mot de passe oublié cliqué');
        openForgotPasswordModal();
    });
    
    // Close modal
    modalClose?.addEventListener('click', () => {
        console.log('[INFO] Fermeture du modal');
        closeForgotPasswordModal();
    });
    
    // Close on background click
    modal?.addEventListener('click', (e) => {
        if (e.target === modal) {
            closeForgotPasswordModal();
        }
    });
    
    // Step 1: Request password reset
    forgotForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        console.log('[SUBMIT] Soumission formulaire forgot-password');
        
        const email = document.getElementById('forgot-email').value.trim();
        const errorSpan = document.getElementById('forgot-email-error');
        const submitBtn = forgotForm.querySelector('button[type="submit"]');
        
        console.log('[DATA] Email saisi:', email);
        
        // Clear previous error
        errorSpan.textContent = '';
        
        // Validation
        if (!email) {
            errorSpan.textContent = 'Email ou nom d\'utilisateur requis';
            return;
        }
        
        // Disable button
        submitBtn.disabled = true;
        submitBtn.querySelector('.btn-text').textContent = 'Envoi en cours...';
        
        try {
            console.log('[API] Appel API POST /auth/forgot-password');
            const response = await APIClient.post('/auth/forgot-password', {
                email: email
            });
            
            console.log('[SUCCESS] Réponse API:', response);
            
            if (response.success) {
                // If test_mode, get reset token directly
                if (response.test_mode && response.reset_link) {
                    const token = response.reset_link.split('token=')[1];
                    console.log('[TOKEN] Token reçu:', token);
                    showResetPasswordForm(token);
                } else {
                    // Show step 2: confirmation message
                    showForgotPasswordStep(2);
                    // After 3 seconds, show token input
                    setTimeout(() => {
                        showResetPasswordForm(null);
                    }, 3000);
                }
            } else {
                errorSpan.textContent = response.message || 'Erreur lors de l\'envoi';
            }
        } catch (error) {
            console.error('[ERROR] Erreur forgot-password:', error);
            errorSpan.textContent = error.message || 'Erreur serveur';
        } finally {
            submitBtn.disabled = false;
            submitBtn.querySelector('.btn-text').textContent = 'Envoyer le lien';
        }
    });
    
    // Step 3: Reset password
    resetForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const newPassword = document.getElementById('new-password').value;
        const newPasswordConfirm = document.getElementById('new-password-confirm').value;
        const token = document.getElementById('reset-token').value;
        const submitBtn = resetForm.querySelector('button[type="submit"]');
        const errorSpan = document.getElementById('reset-error');
        
        // Clear previous errors
        clearErrors(['new-password', 'new-password-confirm', 'reset']);
        
        // Validation
        let hasErrors = false;
        
        if (!newPassword) {
            showFieldError('new-password', 'Mot de passe requis');
            hasErrors = true;
        } else if (!FormValidator.validatePassword(newPassword)) {
            showFieldError('new-password', 'Mot de passe invalide (8+ caractères, majuscule, minuscule, chiffre)');
            hasErrors = true;
        }
        
        if (newPassword !== newPasswordConfirm) {
            showFieldError('new-password-confirm', 'Les mots de passe ne correspondent pas');
            hasErrors = true;
        }
        
        if (hasErrors) return;
        
        // Disable button
        submitBtn.disabled = true;
        submitBtn.querySelector('.btn-text').textContent = 'Réinitialisation...';
        
        try {
            const response = await APIClient.post('/auth/reset-password', {
                token: token,
                new_password: newPassword
            });
            
            if (response.success) {
                // Show success
                showForgotPasswordStep(4);
            } else {
                errorSpan.textContent = response.message || 'Erreur de réinitialisation';
            }
        } catch (error) {
            console.error('[ERROR] Erreur reset-password:', error);
            errorSpan.textContent = error.message || 'Erreur serveur';
        } finally {
            submitBtn.disabled = false;
            submitBtn.querySelector('.btn-text').textContent = 'Réinitialiser le mot de passe';
        }
    });
    
    // Back to login button
    backToLoginBtn?.addEventListener('click', () => {
        closeForgotPasswordModal();
        // Focus on login form
        document.getElementById('login-email').focus();
    });
    
    // Password validation real-time
    const newPasswordInput = document.getElementById('new-password');
    newPasswordInput?.addEventListener('input', (e) => {
        validatePasswordStrength(e.target.value);
    });
}

function openForgotPasswordModal() {
    const modal = document.getElementById('forgot-password-modal');
    modal.classList.remove('hidden');
    showForgotPasswordStep(1);
    document.getElementById('forgot-email').focus();
}

function closeForgotPasswordModal() {
    const modal = document.getElementById('forgot-password-modal');
    const forgotForm = document.getElementById('forgot-form');
    const resetForm = document.getElementById('reset-form');
    
    modal?.classList.add('hidden');
    
    // Reset forms
    forgotForm?.reset();
    resetForm?.reset();
    clearErrors(['forgot-email', 'forgot', 'new-password', 'new-password-confirm', 'reset']);
}

function showForgotPasswordStep(step) {
    // Hide all steps
    document.getElementById('forgot-step-1')?.classList.add('hidden');
    document.getElementById('forgot-step-2')?.classList.add('hidden');
    document.getElementById('forgot-step-3')?.classList.add('hidden');
    document.getElementById('forgot-step-4')?.classList.add('hidden');
    
    // Show specific step
    document.getElementById(`forgot-step-${step}`)?.classList.remove('hidden');
}

function showResetPasswordForm(token) {
    if (!token) {
        // Show manual token input
        const manualTokenInput = prompt('Veuillez entrer le token de réinitialisation reçu par email:');
        if (!manualTokenInput) {
            showForgotPasswordStep(1);
            return;
        }
        token = manualTokenInput;
    }
    
    document.getElementById('reset-token').value = token;
    showForgotPasswordStep(3);
}

function validatePasswordStrength(password) {
    const requirements = {
        length: password.length >= 8,
        uppercase: /[A-Z]/.test(password),
        lowercase: /[a-z]/.test(password),
        number: /\d/.test(password)
    };
    
    document.getElementById('req-length')?.classList.toggle('valid', requirements.length);
    document.getElementById('req-uppercase')?.classList.toggle('valid', requirements.uppercase);
    document.getElementById('req-lowercase')?.classList.toggle('valid', requirements.lowercase);
    document.getElementById('req-number')?.classList.toggle('valid', requirements.number);
}

/**
 * Redirect to app
 */
function redirectToApp() {
    if (SessionManager.isAdmin()) {
        window.location.href = '/admin.html';
    } else {
        window.location.href = '/app.html';
    }
}

/**
 * Auto-logout on token expiry or session timeout
 */
window.addEventListener('blur', () => {
    // Could implement session timeout here
});
