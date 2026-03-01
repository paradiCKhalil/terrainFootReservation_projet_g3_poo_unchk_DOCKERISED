/**
 * API Client - SenStade
 * Gère tous les appels à l'API backend
 */

const API_BASE_URL = `/api/v1`;

class APIClient {
    /**
     * Effectue une requête HTTP avec gestion d'erreur
     */
    static async request(endpoint, options = {}) {
        const url = `${API_BASE_URL}${endpoint}`;
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'include',  // Envoyer les cookies avec les requêtes
        };
        const finalOptions = { ...defaultOptions, ...options };
        
        try {
            const response = await fetch(url, finalOptions);
            let data;
            
            try {
                data = await response.json();
            } catch (parseError) {
                console.error('Erreur JSON parsing:', parseError);
                data = { error: 'Réponse non-JSON du serveur' };
            }
            
            if (!response.ok) {
                // Extraire le message d'erreur correctement
                let errorMessage = `Erreur ${response.status}`;
                
                if (data.detail) {
                    if (typeof data.detail === 'string') {
                        errorMessage = data.detail;
                    } else if (Array.isArray(data.detail)) {
                        // Erreurs de validation Pydantic
                        errorMessage = data.detail.map(err => {
                            if (typeof err === 'object') {
                                return `${err.msg} (${err.loc?.join('.')})`;
                            }
                            return String(err);
                        }).join('; ');
                    } else if (typeof data.detail === 'object') {
                        errorMessage = JSON.stringify(data.detail);
                    }
                }
                
                console.error(`[ERROR] Erreur API ${response.status}:`, errorMessage, 'Response:', data);
                throw new Error(errorMessage);
            }
            
            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    /**
     * GET request
     */
    static get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    }

    /**
     * POST request
     */
    static post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    /**
     * PUT request
     */
    static put(endpoint, data) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data),
        });
    }

    /**
     * DELETE request
     */
    static delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }

    /**
     * POST request avec FormData (pour fichiers multipart/form-data)
     */
    static postForm(endpoint, formData) {
        const url = `${API_BASE_URL}${endpoint}`;
        return fetch(url, {
            method: 'POST',
            body: formData,
            credentials: 'include'
        })
        .then(response => response.json())
        .then(data => {
            if (!data.success) {
                throw new Error(data.message || 'Erreur lors de la requête');
            }
            return data;
        })
        .catch(error => {
            console.error('API Error:', error);
            throw error;
        });
    }

    /**
     * PUT request avec FormData (pour fichiers multipart/form-data)
     */
    static putForm(endpoint, formData) {
        const url = `${API_BASE_URL}${endpoint}`;
        return fetch(url, {
            method: 'PUT',
            body: formData,
            credentials: 'include'
        })
        .then(response => response.json())
        .then(data => {
            if (!data.success) {
                throw new Error(data.message || 'Erreur lors de la requête');
            }
            return data;
        })
        .catch(error => {
            console.error('API Error:', error);
            throw error;
        });
    }

    /* ====== AUTHENTICATION ====== */

    static async register(userData) {
        return this.post('/auth/register', userData);
    }

    static async login(email, password) {
        return this.post('/auth/login', { email, password });
    }

    static async getCurrentUser() {
        return this.get('/auth/me');
    }

    static async logout() {
        return this.post('/auth/logout', {});
    }

    static async changePassword(currentPassword, newPassword) {
        return this.post('/auth/change-password', {
            current_password: currentPassword,
            new_password: newPassword,
        });
    }

    static async updateUserPassword(data) {
        return this.post('/auth/profile/update-password', {
            current_password: data.current_password,
            new_password: data.new_password
        });
    }

    static async updateUserProfile(data) {
        return this.post('/auth/profile/update', {
            first_name: data.first_name,
            last_name: data.last_name
        });
    }

    static async updateUserEmail(data) {
        return this.post('/auth/profile/update-email', {
            new_email: data.new_email,
            password: data.password
        });
    }

    static async updateUserPhone(data) {
        return this.post('/auth/profile/update-phone', {
            new_phone: data.new_phone,
            password: data.password
        });
    }

    static async decryptField(encryptedValue) {
        return this.post('/auth/decrypt-field', {
            encrypted_value: encryptedValue
        });
    }

    /* ====== TERRAINS ====== */

    static async getTerrains() {
        return this.get('/terrains');
    }

    static async getTerrainDetails(terrainId) {
        return this.get(`/terrains/${terrainId}`);
    }

    /* ====== RESERVATIONS ====== */

    static async createReservation(data) {
        return this.post('/reservations', data);
    }

    static async getUserReservations(statut = null) {
        const params = statut ? `?statut=${statut}` : '';
        return this.get(`/reservations/user/me${params}`);
    }

    static async getReservationDetails(reservationId) {
        return this.get(`/reservations/${reservationId}`);
    }

    static async confirmReservation(reservationId) {
        return this.post(`/reservations/${reservationId}/confirm`, {});
    }

    static async cancelReservation(reservationId, reason = '') {
        return this.post(`/reservations/${reservationId}/cancel`, { reason });
    }

    /* ====== PAYMENTS ====== */

    static async createPayment(data) {
        return this.post('/payments', data);
    }

    static async getAllPayments(filter = {}) {
        const params = new URLSearchParams(filter).toString();
        return this.get(`/payments${params ? '?' + params : ''}`);
    }

    static async getPaymentStatus(referenceId) {
        return this.get(`/payments/${referenceId}`);
    }

    /* ====== TICKETS ====== */

    static async createTicket(data) {
        return this.post('/tickets', data);
    }

    static async getUserTickets(statut = null) {
        const params = statut ? `?statut=${statut}` : '';
        return this.get(`/tickets/user/me${params}`);
    }

    static async getTicketDetails(ticketId) {
        return this.get(`/tickets/${ticketId}`);
    }

    static async validateTicket(ticketId) {
        return this.post(`/tickets/${ticketId}/validate`, {});
    }

    /* ====== FEEDBACK ====== */

    static async createFeedback(data) {
        return this.post('/feedbacks', data);
    }

    static async getUserFeedbacks() {
        return this.get('/feedbacks/user/me');
    }

    static async getAllFeedbacks(filters = {}) {
        const params = new URLSearchParams(filters).toString();
        return this.get(`/feedbacks${params ? '?' + params : ''}`);
    }

    /* ====== TEAMS ====== */

    static async createTeam(data) {
        return this.post('/teams', data);
    }

    static async getUserTeams() {
        return this.get('/teams/user/me');
    }

    static async getTeamDetails(teamId) {
        return this.get(`/teams/${teamId}`);
    }

    static async updateTeam(teamId, data) {
        return this.put(`/teams/${teamId}`, data);
    }

    static async deleteTeam(teamId) {
        return this.delete(`/teams/${teamId}`);
    }

    static async createGroupReservation(teamId, data) {
        return this.post(`/teams/${teamId}/reservations`, data);
    }

    static async getTeamReservations(teamId) {
        return this.get(`/teams/${teamId}/reservations`);
    }

    /* ====== ADMIN ====== */

    static async getAdminDashboard() {
        return this.get('/admin/dashboard');
    }

    static async getAdminAnalytics() {
        return this.get('/admin/analytics/dashboard');
    }

    static async getAdminReports(period = 'month') {
        return this.get(`/admin/reports?period=${period}`);
    }

    static async getAdminFeedbacks(filters = {}) {
        const params = new URLSearchParams(filters).toString();
        return this.get(`/admin/feedbacks${params ? '?' + params : ''}`);
    }

    static async markFeedbackAsRead(feedbackId) {
        return this.post(`/admin/feedbacks/${feedbackId}/mark-read`, {});
    }

    static async replyToFeedback(feedbackId, reponse) {
        return this.post(`/admin/feedbacks/${feedbackId}/reply`, { reponse });
    }

    static async getAdminReservations(filters = {}) {
        const params = new URLSearchParams(filters).toString();
        return this.get(`/admin/reservations${params ? '?' + params : ''}`);
    }

    static async confirmReservationAdmin(reservationId) {
        return this.post(`/admin/reservations/${reservationId}/confirm`, {});
    }

    static async cancelReservationAdmin(reservationId, reason = '') {
        return this.post(`/admin/reservations/${reservationId}/cancel`, { reason });
    }

    static async createTerrainAdmin(formData) {
        // Si c'est une FormData (avec fichier), utiliser uploadFile
        if (formData instanceof FormData) {
            return this.uploadFile('/admin/terrains', formData);
        }
        // Sinon, utiliser la méthode POST standard
        return this.post('/admin/terrains', formData);
    }

    static async updateTerrainAdmin(terrainId, formData) {
        // Si c'est une FormData (avec fichier), utiliser uploadFile avec PUT
        if (formData instanceof FormData) {
            return this.uploadFile(`/admin/terrains/${terrainId}`, formData, 'PUT');
        }
        // Sinon, utiliser la méthode PUT standard
        return this.put(`/admin/terrains/${terrainId}`, formData);
    }

    static async deleteTerrainAdmin(terrainId) {
        return this.delete(`/admin/terrains/${terrainId}`);
    }
    
    static async uploadFile(endpoint, formData, method = 'POST') {
        const url = `${API_BASE_URL}${endpoint}`;
        const options = {
            method: method,  // Utiliser la méthode passée en paramètre
            credentials: 'include',  // Envoyer les cookies
            body: formData  // FormData sera converti avec Content-Type: multipart/form-data
        };
        
        try {
            const response = await fetch(url, options);
            const data = await response.json();
            
            if (!response.ok) {
                // Extraire le message d'erreur correctement
                let errorMessage = `Erreur ${response.status}`;
                
                if (data.detail) {
                    if (typeof data.detail === 'string') {
                        errorMessage = data.detail;
                    } else if (Array.isArray(data.detail)) {
                        // Erreurs de validation Pydantic
                        errorMessage = data.detail.map(err => {
                            if (typeof err === 'object') {
                                return `${err.msg} (${err.loc?.join('.')})`;
                            }
                            return String(err);
                        }).join('; ');
                    } else if (typeof data.detail === 'object') {
                        errorMessage = JSON.stringify(data.detail);
                    }
                }
                
                throw new Error(errorMessage);
            }
            
            return data;
        } catch (error) {
            console.error('Upload Error:', error);
            throw error;
        }
    }

    static async getAdminPayments(filters = {}) {
        const params = new URLSearchParams(filters).toString();
        return this.get(`/admin/payments${params ? '?' + params : ''}`);
    }

    static async getAdminTickets(filters = {}) {
        const params = new URLSearchParams(filters).toString();
        return this.get(`/admin/billets${params ? '?' + params : ''}`);
    }

    static async createAdminUser(data) {
        return this.post('/admin/users', data);
    }

    static async getAdminUsers(filters = {}) {
        const params = new URLSearchParams(filters).toString();
        return this.get(`/admin/users${params ? '?' + params : ''}`);
    }

    static async getUserDetails(userId) {
        return this.get(`/admin/users/${userId}`);
    }

    static async updateUserRole(userId, nouveauRole) {
        return this.put(`/admin/users/${userId}/role`, { nouvelle_role: nouveauRole });
    }

    static async deleteUser(userId) {
        return this.delete(`/admin/users/${userId}`);
    }

    static async disableAdminUser(userId, reason = '') {
        return this.post(`/admin/users/${userId}/disable`, { reason });
    }

    /* ====== MATCHS ADMIN ====== */

    static async getAdminMatchs() {
        return this.get('/admin/matchs');
    }

    static async createAdminMatch(formData) {
        // formData doit être un FormData object avec: nom, equipe_1, equipe_2, date_match, description, localisation, image_url
        return this.postForm('/admin/matchs', formData);
    }

    static async updateAdminMatch(matchId, formData) {
        return this.putForm(`/admin/matchs/${matchId}`, formData);
    }

    static async deleteAdminMatch(matchId) {
        return this.delete(`/admin/matchs/${matchId}`);
    }

    /* ====== HEALTH ====== */

    static async healthCheck() {
        return this.get('/health');
    }
}

/**
 * Utility Functions
 */

function formatPrice(amount) {
    return new Intl.NumberFormat('fr-SN', {
        style: 'currency',
        currency: 'XOF',
    }).format(amount);
}

function formatDate(dateString) {
    return new Intl.DateTimeFormat('fr-SN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
    }).format(new Date(dateString));
}

function formatDateShort(dateString) {
    return new Intl.DateTimeFormat('fr-SN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
    }).format(new Date(dateString));
}

function getStatusBadgeClass(status) {
    const statusMap = {
        'en_attente': 'en_attente',
        'confirmée': 'confirmée',
        'annulée': 'annulée',
        'expirée': 'expirée',
        'complete': 'confirmée',
        'remboursée': 'annulée',
        'utilisé': 'confirmée',
        'valide': 'confirmée',
        'lu': 'confirmée',
        'traité': 'confirmée',
        'non_lu': 'en_attente',
    };
    return statusMap[status] || 'en_attente';
}

function translateStatus(status) {
    const translations = {
        'en_attente': 'En attente',
        'confirmee': 'Confirmée',
        'annulee': 'Annulée',
        'expirée': 'Expirée',
        'complete': 'Complété',
        'remboursée': 'Remboursée',
        'utilisé': 'Utilisé',
        'valide': 'Valide',
        'lu': 'Lu',
        'traité': 'Traité',
        'non_lu': 'Non lu',
    };
    return translations[status] || status;
}

function translateCategory(category) {
    const translations = {
        'terrain': 'Qualité du terrain',
        'service': 'Qualité du service',
        'paiement': 'Paiement',
        'general': 'Général',
        'autre': 'Autre',
        'wave': 'Wave',
        'orange_money': 'Orange Money',
        'carte': 'Carte',
    };
    return translations[category] || category;
}

function translateRole(role) {
    const translations = {
        'ADMIN_FULL': 'Admin Complet',
        'ADMIN_BILLETS': 'Admin Billets',
        'ADMIN_TERRAINS': 'Admin Terrains',
        'ADMIN_RESERVATIONS': 'Admin Réservations',
        'USER': 'Utilisateur',
    };
    return translations[role] || role;
}

function showNotification(message, type = 'success', duration = 3000) {
    let toast = document.getElementById('notification-toast');
    
    // Créer le toast s'il n'existe pas
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'notification-toast';
        toast.className = 'notification-toast hidden';
        toast.innerHTML = '<div class="notification-message"></div>';
        document.body.appendChild(toast);
    }
    
    const messageEl = toast.querySelector('.notification-message');
    if (!messageEl) {
        console.error('Toast message element not found');
        return;
    }
    
    // Remove previous classes
    toast.classList.remove('success', 'error', 'warning');
    // Add new class
    if (type !== 'success') {
        toast.classList.add(type);
    }
    
    messageEl.textContent = message;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, duration);
}

function showError(message, duration = 4000) {
    showNotification(message, 'error', duration);
}

function showWarning(message, duration = 4000) {
    showNotification(message, 'warning', duration);
}

function showSuccess(message, duration = 3000) {
    showNotification(message, 'success', duration);
}

/**
 * Storage Management
 */
const StorageManager = {
    set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (e) {
            console.error('Storage error:', e);
        }
    },

    get(key, defaultValue = null) {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (e) {
            console.error('Storage error:', e);
            return defaultValue;
        }
    },

    remove(key) {
        try {
            localStorage.removeItem(key);
        } catch (e) {
            console.error('Storage error:', e);
        }
    },

    clear() {
        try {
            localStorage.clear();
        } catch (e) {
            console.error('Storage error:', e);
        }
    },
};

/**
 * User Session Management
 */
const SessionManager = {
    getCurrentUser() {
        return StorageManager.get('currentUser', null);
    },

    setCurrentUser(user) {
        StorageManager.set('currentUser', user);
    },

    isAuthenticated() {
        return this.getCurrentUser() !== null;
    },

    isAdmin() {
        const user = this.getCurrentUser();
        if (!user) return false;
        
        const adminRoles = [
            'admin_full',
            'admin_billets',
            'admin_terrains',
            'admin_reservations',
            'ADMIN_FULL',
            'ADMIN_BILLETS',
            'ADMIN_TERRAINS',
            'ADMIN_RESERVATIONS'
        ];
        
        return adminRoles.includes(user.role);
    },

    hasAdminScope(requiredRole = 'admin_full') {
        const user = this.getCurrentUser();
        if (!user) return false;
        
        if (user.role === 'admin_full' || user.role === 'ADMIN_FULL') return true;
        return user.role === requiredRole;
    },

    logout() {
        StorageManager.clear();
    },
};

/**
 * Form Validation
 */
const FormValidator = {
    validateEmail(email) {
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    },

    validatePassword(password) {
        return password.length >= 12 &&
               /[A-Z]/.test(password) &&
               /[a-z]/.test(password) &&
               /[0-9]/.test(password) &&
               /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password);
    },

    validatePhone(phone) {
        return /^[+]?[(]?[0-9]{1,4}[)]?[-\s.]?[(]?[0-9]{1,4}[)]?[-\s.]?[0-9]{1,9}$/.test(phone);
    },

    validateUsername(username) {
        return username.length >= 3 && /^[a-zA-Z0-9_-]+$/.test(username);
    },

    getPasswordStrength(password) {
        let strength = 0;
        
        if (password.length >= 12) strength++;
        if (password.length >= 16) strength++;
        if (/[a-z]/.test(password)) strength++;
        if (/[A-Z]/.test(password)) strength++;
        if (/[0-9]/.test(password)) strength++;
        if (/[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password)) strength++;
        
        if (strength <= 2) return 'weak';
        if (strength <= 4) return 'medium';
        return 'strong';
    },

    checkPasswordRequirements(password) {
        return {
            length: password.length >= 12,
            uppercase: /[A-Z]/.test(password),
            lowercase: /[a-z]/.test(password),
            digits: /[0-9]/.test(password),
            special: /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password),
        };
    },
};
