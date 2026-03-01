/**
 * Admin Dashboard Script
 * Gère l'interface d'administration complète
 */

let currentUser = null;
let currentAdminPage = 'overview';
let notificationPollInterval = null;  // Interval ID for polling notifications

/**
 * Badge Management Functions
 */
function showAdminBadge(badgeId) {
    const badge = document.getElementById(badgeId);
    if (badge) badge.classList.remove('hidden');
}

function hideAdminBadge(badgeId) {
    const badge = document.getElementById(badgeId);
    if (badge) badge.classList.add('hidden');
}

function updateAdminBadgeCount(type, count) {
    const badgeId = `badge-${type}`;
    const badge = document.getElementById(badgeId);
    if (badge) {
        badge.textContent = count;
        if (count > 0) showAdminBadge(badgeId);
        else hideAdminBadge(badgeId);
    }
}

document.addEventListener('DOMContentLoaded', async () => {
    // Check authentication and admin status
    if (!SessionManager.isAuthenticated() || !SessionManager.isAdmin()) {
        window.location.href = '/index.html';
        return;
    }
    
    currentUser = SessionManager.getCurrentUser();
    
    // Update UI
    updateAdminGreeting();
    
    // Initialize role-based access control
    initRoleBasedAccess();
    
    // Initialize navigation
    initAdminNavigation();
    
    // Initialize all admin sections
    initOverview();
    initUsers();
    initTerrains();
    initMatchs();
    initReservations();
    initBillets();
    initPayments();
    initFeedbacks();
    initReports();
    
    // Initialize modals
    initAdminModals();
    
    // Load initial data
    await loadOverviewData();
    
    // Initialize notification badges polling
    await loadAdminNotificationCounts();
    notificationPollInterval = setInterval(async () => {
        await loadAdminNotificationCounts();
    }, 30000); // Poll every 30 seconds
});

/**
 * Load admin notification counts from server
 */
async function loadAdminNotificationCounts() {
    try {
        const response = await APIClient.get('/admin/notification-counts');
        if (response.success) {
            updateAdminBadgeCount('reservations', response.data.unread_reservations || 0);
            updateAdminBadgeCount('billets', response.data.unread_tickets || 0);
            updateAdminBadgeCount('feedbacks', response.data.unread_feedbacks || 0);
        }
    } catch (error) {
        console.error('Error loading admin notification counts:', error);
    }
}

/**
 * Navigation
 */
function initAdminNavigation() {
    const navLinks = document.querySelectorAll('[data-admin-page]');
    
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            
            const page = link.dataset.adminPage;
            if (!page) return;
            
            // Check access permission
            if (!canAccessPage(page)) {
                showError(`Vous n'avez pas accès à cette page`);
                return;
            }
            
            // Update active state
            navLinks.forEach(l => {
                if (l.dataset.adminPage === page) {
                    l.classList.add('active');
                } else {
                    l.classList.remove('active');
                }
            });
            
            // Show page
            showAdminPage(page);
            
            // Clear badge when tab is clicked
            if (page === 'reservations') {
                hideAdminBadge('badge-reservations');
            } else if (page === 'billets') {
                hideAdminBadge('badge-billets');
            } else if (page === 'feedbacks') {
                hideAdminBadge('badge-feedbacks');
            }
        });
    });
    
    // User menu
    const userMenuBtn = document.querySelector('.user-menu-btn');
    const userMenu = document.querySelector('.user-menu');
    
    userMenuBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        userMenu.classList.toggle('show');
    });
    
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.navbar-user')) {
            userMenu.classList.remove('show');
        }
    });
    
    // Menu links
    document.getElementById('admin-logout-link').addEventListener('click', (e) => {
        e.preventDefault();
        logout();
    });
}

/**
 * Role-based access control initialization
 */
function initRoleBasedAccess() {
    // Hide navigation items based on role
    const navLinks = document.querySelectorAll('[data-admin-page][data-require-role]');
    
    console.log('[INIT] Initializing Role-Based Access Control');
    console.log('[USER] Current User:', currentUser);
    console.log('📌 User Role:', currentUser?.role);
    console.log('[LINKS] Total nav links with role requirement:', navLinks.length);
    
    navLinks.forEach(link => {
        const page = link.dataset.adminPage;
        const requiredRoles = link.dataset.requireRole;
        const hasAccess = userHasAccessToLink(requiredRoles);
        
        console.log(`  - Page: ${page}, Required: "${requiredRoles}", Access: ${hasAccess}`);
        
        if (!hasAccess) {
            link.style.display = 'none';
        }
    });
    
    // Set default page based on role
    const userRole = currentUser?.role;
    let defaultPage = 'overview';
    
    if (userRole === 'ADMIN_TERRAINS') {
        defaultPage = 'terrains';
    } else if (userRole === 'ADMIN_BILLETS') {
        defaultPage = 'billets';
    } else if (userRole === 'ADMIN_RESERVATIONS') {
        defaultPage = 'reservations';
    }
    
    // Load default page
    if (defaultPage !== 'overview') {
        setTimeout(() => {
            const defaultLink = document.querySelector(`[data-admin-page="${defaultPage}"]`);
            if (defaultLink) {
                defaultLink.click();
            }
        }, 100);
    }
}

/**
 * Vérifier si l'utilisateur a accès basé sur la liste de rôles requis
 * @param {string} requiredRoles - Rôles séparés par des virgules (ex: "ADMIN_FULL,ADMIN_TERRAINS")
 */
function userHasAccessToLink(requiredRoles) {
    let userRole = currentUser?.role;
    
    if (!requiredRoles || !userRole) {
        return false;
    }
    
    // Normaliser le rôle de l'utilisateur en majuscules
    userRole = String(userRole).toUpperCase();
    
    // Parser les rôles (séparés par des virgules et des espaces)
    const roles = requiredRoles.split(',').map(r => r.trim().toUpperCase());
    
    // Vérifier si le rôle de l'utilisateur est dans la liste
    return roles.includes(userRole);
}

/**
 * Check if user can access a specific page
 */
function canAccessPage(pageName) {
    let userRole = currentUser?.role;
    
    // Normaliser le rôle de l'utilisateur en majuscules
    if (userRole) {
        userRole = String(userRole).toUpperCase();
    }
    
    // ADMIN_FULL a accès à toutes les pages
    if (userRole === 'ADMIN_FULL') {
        return true;
    }
    
    // Vérifier si la page est accessible pour le rôle spécifique
    const pageAccess = {
        'overview': true, // Tous les admins peuvent accéder à l'aperçu
        'reports': false,
        'users': false,
        'terrains': userRole === 'ADMIN_TERRAINS',
        'reservations': userRole === 'ADMIN_RESERVATIONS',
        'billets': userRole === 'ADMIN_BILLETS',
        'payments': false,
        'feedbacks': false,
        'support': false
    };
    
    return pageAccess[pageName] || false;
}

/**
 * Navigation
 */
function showAdminPage(pageName) {
    // Check access permission
    if (!canAccessPage(pageName)) {
        showError(`Vous n'avez pas accès à cette page`);
        return;
    }
    
    currentAdminPage = pageName;
    
    // Hide all pages
    document.querySelectorAll('.admin-page').forEach(page => {
        page.classList.remove('active');
    });
    
    // Show selected page
    const page = document.getElementById(`${pageName}-page`);
    if (page) {
        page.classList.add('active');
        
        // Load data based on page
        if (pageName === 'users') {
            loadAdminUsers();
        } else if (pageName === 'terrains') {
            loadAdminTerrains();
        } else if (pageName === 'matchs') {
            loadAdminMatchs();
        } else if (pageName === 'reservations') {
            loadAdminReservations();
        } else if (pageName === 'billets') {
            loadAdminBillets();
        } else if (pageName === 'payments') {
            loadAdminPayments();
        } else if (pageName === 'feedbacks') {
            loadAdminFeedbacks();
        } else if (pageName === 'reports') {
            loadReports();
        }
    }
}

/**
 * Update admin greeting
 */
function updateAdminGreeting() {
    const greeting = document.getElementById('admin-greeting');
    if (currentUser && greeting) {
        greeting.textContent = `<i class="fas fa-user"></i> ${currentUser.username} (${translateRole(currentUser.role)})`;
    }
}

/**
 * Logout
 */
async function logout() {
    SessionManager.logout();
    window.location.href = '/index.html';
}

/* ====== OVERVIEW ====== */

async function initOverview() {
    // Refresh button
    document.getElementById('last-update').parentElement.addEventListener('click', async () => {
        await loadOverviewData();
    });
}

async function loadOverviewData() {
    try {
        const response = await APIClient.getAdminAnalytics();
        const data = response.data || {};
        
        // Update metrics
        document.getElementById('metric-users').textContent = data.total_users || 0;
        document.getElementById('metric-reservations').textContent = data.total_reservations || 0;
        document.getElementById('metric-revenue').textContent = formatPrice(data.revenus_totaux || 0);
        document.getElementById('metric-payments').textContent = data.paiements_complets || 0;
        
        // Update timestamp
        const time = new Date().toLocaleTimeString('fr-SN');
        document.getElementById('last-update').textContent = `Mis à jour: ${time}`;
        
        // Load charts and get report data
        await loadChartsData();
        
        // Mock activity log
        const activityLog = document.getElementById('activity-log');
        activityLog.innerHTML = `
            <div class="activity-log-item">
                <p><i class="fas fa-chart-line"></i> Nouvelle réservation créée</p>
            </div>
            <div class="activity-log-item">
                <p><i class="fas fa-credit-card"></i> Paiement reçu</p>
            </div>
            <div class="activity-log-item">
                <p><i class="fas fa-user-plus"></i> Nouvel utilisateur inscrit</p>
            </div>
            <div class="activity-log-item">
                <p>💬 Feedback reçu</p>
            </div>
        `;
        
    } catch (error) {
        console.error('Error loading overview data:', error);
        showError('Erreur lors du chargement des données');
    }
}

/**
 * Load and render charts with real data
 */
let charts = {}; // Store chart instances

async function loadChartsData() {
    try {
        const response = await APIClient.getAdminReports('month');
        if (!response.success) {
            console.error('Failed to load reports data');
            return;
        }
        
        const data = response.data;
        
        // Destroy existing charts if they exist
        Object.values(charts).forEach(chart => {
            if (chart) chart.destroy();
        });
        
        // === Terrain Usage Chart ===
        const terrainCtx = document.getElementById('reservations-chart');
        if (terrainCtx && data.terrain_usage && data.terrain_usage.items.length > 0) {
            const terrainNames = data.terrain_usage.items.map(t => t.nom);
            const terrainReservations = data.terrain_usage.items.map(t => t.reservations);
            
            charts.reservations = new Chart(terrainCtx, {
                type: 'bar',
                data: {
                    labels: terrainNames,
                    datasets: [{
                        label: 'Réservations',
                        data: terrainReservations,
                        backgroundColor: 'rgba(52, 152, 219, 0.7)',
                        borderColor: 'rgba(52, 152, 219, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            display: true,
                            position: 'top'
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }
        
        // === Revenue Chart ===
        const revenueCtx = document.getElementById('revenue-chart');
        if (revenueCtx && data.terrain_usage && data.terrain_usage.items.length > 0) {
            const terrainNames = data.terrain_usage.items.map(t => t.nom);
            const terrainRevenues = data.terrain_usage.items.map(t => parseFloat(t.revenue));
            
            charts.revenue = new Chart(revenueCtx, {
                type: 'doughnut',
                data: {
                    labels: terrainNames,
                    datasets: [{
                        label: 'Revenus (XOF)',
                        data: terrainRevenues,
                        backgroundColor: [
                            'rgba(46, 204, 113, 0.7)',
                            'rgba(52, 152, 219, 0.7)',
                            'rgba(155, 89, 182, 0.7)',
                            'rgba(230, 126, 34, 0.7)',
                            'rgba(231, 76, 60, 0.7)',
                            'rgba(42, 128, 0, 0.7)',
                            'rgba(0, 128, 128, 0.7)',
                            'rgba(128, 0, 0, 0.7)'
                        ],
                        borderColor: 'rgba(255, 255, 255, 1)',
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
        }
    } catch (error) {
        console.error('Error loading charts data:', error);
    }
}

/* ====== USERS ====== */

function initUsers() {
    document.getElementById('create-admin-btn').addEventListener('click', () => {
        openAdminUserModal();
    });
    
    document.getElementById('users-search').addEventListener('input', (e) => {
        filterUsersTable(e.target.value);
    });
}

async function loadAdminUsers() {
    try {
        const response = await APIClient.getAdminUsers();
        const users = response.data || [];
        
        const tbody = document.getElementById('users-table-body');
        tbody.innerHTML = '';
        
        if (users.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="empty-state">Aucun utilisateur</td></tr>';
            return;
        }
        
        users.forEach(user => {
            const tr = document.createElement('tr');
            
            const statusIcon = user.is_active ? '[ACTIF]' : '[INACTIF]';
            const statusColor = user.is_active ? 'var(--success-color)' : 'var(--danger-color)';
            
            tr.innerHTML = `
                <td>${user.email}</td>
                <td>${user.username}</td>
                <td>${translateRole(user.role)}</td>
                <td><span style="color: ${statusColor}">${statusIcon}</span></td>
                <td>${formatDateShort(user.created_at)}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn btn-secondary btn-sm view-user-btn" data-user-id="${user.id}">Voir</button>
                        ${!user.is_active ? '<button class="btn btn-success btn-sm enable-user-btn">Activer</button>' : ''}
                    </div>
                </td>
            `;
            
            tbody.appendChild(tr);
        });
        
        // Ajouter les event listeners pour les boutons "Voir"
        document.querySelectorAll('.view-user-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const userId = btn.dataset.userId;
                const user = users.find(u => u.id == userId);
                if (user) {
                    showUserDetailsModal(user);
                }
            });
        });
        
    } catch (error) {
        console.error('Error loading users:', error);
        showError('Erreur lors du chargement des utilisateurs');
    }
}

async function showUserDetailsModal(user) {
    try {
        // Charger les détails complets avec historique
        const response = await APIClient.getUserDetails(user.id);
        const userDetails = response.data;
        
        // Construire le contenu du modal
        let reservationsHtml = '<div class="history-section"><h4>Historique des réservations</h4>';
        
        if (userDetails.reservations && userDetails.reservations.length > 0) {
            reservationsHtml += '<div class="history-list">';
            userDetails.reservations.forEach(res => {
                const dateDebut = new Date(res.date_debut).toLocaleDateString('fr-FR');
                const dateFin = new Date(res.date_fin).toLocaleDateString('fr-FR');
                reservationsHtml += `
                    <div class="history-item">
                        <div><strong>Réservation #${res.id}</strong></div>
                        <div>${dateDebut} au ${dateFin}</div>
                        <div>Prix: ${res.prix} XOF - Statut: ${res.statut}</div>
                    </div>
                `;
            });
            reservationsHtml += '</div>';
        } else {
            reservationsHtml += '<p style="color: var(--text-light); margin: 1rem 0;">Aucune réservation</p>';
        }
        reservationsHtml += '</div>';
        
        let billetsHtml = '<div class="history-section"><h4>Historique des billets</h4>';
        
        if (userDetails.billets && userDetails.billets.length > 0) {
            billetsHtml += '<div class="history-list">';
            userDetails.billets.forEach(billet => {
                const dateAchat = billet.date_achat ? new Date(billet.date_achat).toLocaleDateString('fr-FR') : 'N/A';
                billetsHtml += `
                    <div class="history-item">
                        <div><strong>Billet #${billet.id}</strong></div>
                        <div>Quantité: ${billet.quantite} - Prix: ${billet.prix} XOF</div>
                        <div>Date d'achat: ${dateAchat}</div>
                    </div>
                `;
            });
            billetsHtml += '</div>';
        } else {
            billetsHtml += '<p style="color: var(--text-light); margin: 1rem 0;">Aucun billet acheté</p>';
        }
        billetsHtml += '</div>';
        
        const roleOptions = ['USER', 'ADMIN_FULL', 'ADMIN_BILLETS', 'ADMIN_TERRAINS', 'ADMIN_RESERVATIONS'];
        const roleSelectHtml = `
            <select id="user-role-select" style="padding: 0.5rem; border-radius: 4px; border: 1px solid var(--border-color);">
                ${roleOptions.map(role => `<option value="${role}" ${userDetails.role.toUpperCase() === role ? 'selected' : ''}>${translateRole(role)}</option>`).join('')}
            </select>
        `;
        
        const modalContent = `
            <div class="modal-header">
                <h2>Détails utilisateur</h2>
                <button class="modal-close">&times;</button>
            </div>
            <div class="modal-body" style="max-height: 80vh; overflow-y: auto;">
                <div class="user-details-form">
                    <div class="form-group">
                        <label>Nom d'utilisateur</label>
                        <input type="text" value="${userDetails.username}" disabled>
                    </div>
                    <div class="form-group">
                        <label>Email</label>
                        <input type="email" value="${userDetails.email}" disabled>
                    </div>
                    <div class="form-group">
                        <label>Téléphone</label>
                        <input type="tel" value="${userDetails.phone || '-'}" disabled>
                    </div>
                    <div class="form-group">
                        <label>Rôle</label>
                        ${roleSelectHtml}
                    </div>
                    <div class="form-group">
                        <label>Actif</label>
                        <input type="text" value="${userDetails.is_active ? 'Oui' : 'Non'}" disabled>
                    </div>
                    <div class="form-group">
                        <label>Inscrit depuis</label>
                        <input type="text" value="${formatDateShort(userDetails.created_at)}" disabled>
                    </div>
                </div>
                
                ${reservationsHtml}
                ${billetsHtml}
            </div>
            <div class="modal-footer">
                <button class="btn btn-primary update-role-btn">Enregistrer le rôle</button>
                <button class="btn btn-danger delete-user-btn">Supprimer l'utilisateur</button>
                <button class="btn btn-secondary close-modal-btn">Fermer</button>
            </div>
        `;
        
        let modal = document.getElementById('user-details-modal');
        if (!modal) {
            modal = document.createElement('div');
            modal.id = 'user-details-modal';
            modal.className = 'modal';
            document.body.appendChild(modal);
        }
        
        modal.innerHTML = `<div class="modal-content">${modalContent}</div>`;
        modal.classList.remove('hidden');
        
        // Event listeners
        modal.querySelector('.modal-close').addEventListener('click', () => {
            modal.classList.add('hidden');
        });
        
        modal.querySelector('.close-modal-btn').addEventListener('click', () => {
            modal.classList.add('hidden');
        });
        
        // Bouton Enregistrer le rôle
        modal.querySelector('.update-role-btn').addEventListener('click', async () => {
            const newRole = modal.querySelector('#user-role-select').value.toLowerCase();
            try {
                await APIClient.updateUserRole(userDetails.id, newRole);
                showSuccess(`Rôle de ${userDetails.username} mis à jour en ${translateRole(newRole)}`);
                modal.classList.add('hidden');
                // Recharger la liste des utilisateurs
                loadAdminUsers();
            } catch (error) {
                console.error('Error updating user role:', error);
                showError('Erreur lors de la mise à jour du rôle');
            }
        });
        
        // Bouton Supprimer
        modal.querySelector('.delete-user-btn').addEventListener('click', async () => {
            if (confirm(`Êtes-vous sûr de vouloir supprimer ${userDetails.username}? Cette action est irréversible et supprimera toutes ses données (réservations, billets, etc.).`)) {
                try {
                    await APIClient.deleteUser(userDetails.id);
                    showSuccess(`Utilisateur ${userDetails.username} supprimé avec succès`);
                    modal.classList.add('hidden');
                    // Recharger la liste des utilisateurs
                    loadAdminUsers();
                } catch (error) {
                    console.error('Error deleting user:', error);
                    showError('Erreur lors de la suppression de l\'utilisateur');
                }
            }
        });
        
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.classList.add('hidden');
            }
        });
        
    } catch (error) {
        console.error('Error loading user details:', error);
        showError('Erreur lors du chargement des détails utilisateur');
    }
}

function filterUsersTable(query) {
    const rows = document.querySelectorAll('#users-table-body tr');
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(query.toLowerCase()) ? '' : 'none';
    });
}

/* ====== TERRAINS ====== */

function initTerrains() {
    document.getElementById('create-terrain-btn').addEventListener('click', () => {
        openAdminTerrainModal();
    });
    
    document.getElementById('terrains-search').addEventListener('input', (e) => {
        filterTerrainCards(e.target.value);
    });
}

async function loadAdminTerrains() {
    try {
        const response = await APIClient.getTerrains();
        const terrains = response.data || [];
        
        const grid = document.getElementById('terrains-admin-grid');
        grid.innerHTML = '';
        
        if (terrains.length === 0) {
            grid.innerHTML = '<p class="empty-state">Aucun terrain</p>';
            return;
        }
        
        terrains.forEach(terrain => {
            const card = createAdminTerrainCard(terrain);
            grid.appendChild(card);
        });
        
    } catch (error) {
        console.error('Error loading terrains:', error);
        showError('Erreur lors du chargement des terrains');
    }
}

function createAdminTerrainCard(terrain) {
    const card = document.createElement('div');
    card.className = 'terrain-admin-card';
    
    // Afficher l'image réelle si disponible, sinon emoji
    const imageHtml = terrain.image_url ? 
        `<img src="${terrain.image_url}" alt="${terrain.nom}" style="width: 100%; height: 100%; object-fit: cover;">` :
        `<span><i class="fas fa-futbol"></i></span>`;
    
    card.innerHTML = `
        <div class="terrain-admin-image">${imageHtml}</div>
        <div class="terrain-admin-info">
            <h3>${terrain.nom}</h3>
            <p>${terrain.description || ''}</p>
            <div class="terrain-admin-price">${formatPrice(terrain.prix_par_heure)}/h</div>
            <p><small>${terrain.localisation}</small></p>
            <div class="terrain-admin-actions">
                <button class="btn btn-secondary btn-sm edit-btn">Modifier</button>
                <button class="btn btn-danger btn-sm delete-btn">Supprimer</button>
            </div>
        </div>
    `;
    
    card.querySelector('.edit-btn').addEventListener('click', () => {
        openAdminTerrainModal(terrain);
    });

    card.querySelector('.delete-btn').addEventListener('click', () => {
        if (confirm(`Êtes-vous sûr de vouloir supprimer "${terrain.nom}"? Cette action supprimera aussi toutes ses réservations et est irréversible.`)) {
            deleteTerrainAdmin(terrain.id, terrain.nom);
        }
    });
    
    return card;
}

function filterTerrainCards(query) {
    const cards = document.querySelectorAll('.terrain-admin-card');
    cards.forEach(card => {
        const text = card.textContent.toLowerCase();
        card.style.display = text.includes(query.toLowerCase()) ? '' : 'none';
    });
}

async function deleteTerrainAdmin(terrainId, terrainName) {
    try {
        const response = await APIClient.deleteTerrainAdmin(terrainId);
        
        if (response.success) {
            showSuccess(`Terrain "${terrainName}" supprimé avec succès!`);
            await loadAdminTerrains();
        } else {
            showError(response.message || 'Erreur lors de la suppression du terrain');
        }
    } catch (error) {
        console.error('Erreur:', error);
        showError('Erreur lors de la suppression du terrain');
    }
}

/* ====== MATCHS ====== */

function initMatchs() {
    document.getElementById('create-match-btn').addEventListener('click', () => {
        showCreateMatchModal();
    });
    
    document.getElementById('matchs-search').addEventListener('input', (e) => {
        filterMatchsTable(e.target.value);
    });
}

async function loadAdminMatchs() {
    try {
        console.log('[LOAD] Chargement des matchs...');
        const response = await APIClient.getAdminMatchs();
        console.log('[SUCCESS] Réponse des matchs:', response);
        const matchs = response.data || [];
        
        const grid = document.getElementById('matchs-admin-grid');
        grid.innerHTML = '';
        
        if (matchs.length === 0) {
            grid.innerHTML = '<p class="empty-state">Aucun match créé</p>';
            return;
        }
        
        matchs.forEach(match => {
            const card = document.createElement('div');
            card.className = 'admin-card';
            const matchDate = new Date(match.date_match);
            const formattedDate = matchDate.toLocaleDateString('fr-FR', { 
                year: 'numeric', 
                month: 'long', 
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
            
            card.innerHTML = `
                <div class="card-header">
                    <h3>${match.nom}</h3>
                </div>
                <div class="card-body">
                    <p><strong>Équipes:</strong> ${match.equipe_1} vs ${match.equipe_2}</p>
                    <p><strong>Date:</strong> ${formattedDate}</p>
                    <p><strong>Localisation:</strong> ${match.localisation || 'N/A'}</p>
                    <p><strong>Description:</strong> ${match.description || 'N/A'}</p>
                </div>
                <div class="card-actions">
                    <button class="btn btn-secondary btn-sm edit-match-btn" data-match-id="${match.id}">Modifier</button>
                    <button class="btn btn-danger btn-sm delete-match-btn" data-match-id="${match.id}">Supprimer</button>
                </div>
            `;
            grid.appendChild(card);
        });
        
        // Add event listeners
        document.querySelectorAll('.edit-match-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const matchId = e.target.dataset.matchId;
                showEditMatchModal(matchId);
            });
        });
        
        document.querySelectorAll('.delete-match-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                const matchId = e.target.dataset.matchId;
                if (confirm('Êtes-vous sûr de vouloir supprimer ce match et tous ses billets ?')) {
                    await deleteMatch(matchId);
                }
            });
        });
        
    } catch (error) {
        console.error('[ERROR] Erreur lors du chargement des matchs:', error);
        console.error('   Détails:', error.message, error.response?.data || error.response?.text);
        showError('Erreur lors du chargement des matchs');
    }
}

function filterMatchsTable(query) {
    const cards = document.querySelectorAll('#matchs-admin-grid .admin-card');
    cards.forEach(card => {
        const text = card.textContent.toLowerCase();
        card.style.display = text.includes(query.toLowerCase()) ? '' : 'none';
    });
}

function showCreateMatchModal() {
    const modal = document.createElement('div');
    modal.className = 'modal active';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h2>Créer un nouveau match</h2>
                <button class="modal-close">&times;</button>
            </div>
            <form id="create-match-form" class="form-grid">
                <div class="form-group">
                    <label>Nom du match *</label>
                    <input type="text" id="match-nom" placeholder="Ex: Sénégal vs Mali" required>
                </div>
                <div class="form-group">
                    <label>Équipe 1 *</label>
                    <input type="text" id="match-equipe1" placeholder="Ex: Sénégal" required>
                </div>
                <div class="form-group">
                    <label>Équipe 2 *</label>
                    <input type="text" id="match-equipe2" placeholder="Ex: Mali" required>
                </div>
                <div class="form-group">
                    <label>Date et heure du match *</label>
                    <input type="datetime-local" id="match-date" required>
                </div>
                <div class="form-group">
                    <label>Localisation</label>
                    <input type="text" id="match-localisation" placeholder="Ex: Stade Abdoulaye Wade">
                </div>
                <div class="form-group">
                    <label>Description</label>
                    <textarea id="match-description" placeholder="Description du match" rows="3"></textarea>
                </div>
                <div class="form-group">
                    <label>URL de l'image</label>
                    <input type="url" id="match-image" placeholder="https://...">
                </div>
                <div class="form-actions">
                    <button type="button" class="btn btn-secondary modal-close-btn">Annuler</button>
                    <button type="submit" class="btn btn-primary">Créer le match</button>
                </div>
            </form>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    modal.querySelector('.modal-close').addEventListener('click', () => {
        modal.remove();
    });
    
    modal.querySelector('.modal-close-btn').addEventListener('click', () => {
        modal.remove();
    });
    
    document.getElementById('create-match-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const formData = new FormData();
        formData.append('nom', document.getElementById('match-nom').value);
        formData.append('equipe_1', document.getElementById('match-equipe1').value);
        formData.append('equipe_2', document.getElementById('match-equipe2').value);
        
        // Convertir le datetime-local en ISO format
        const dateInput = document.getElementById('match-date').value;
        if (dateInput) {
            formData.append('date_match', new Date(dateInput).toISOString());
        }
        
        formData.append('localisation', document.getElementById('match-localisation').value);
        formData.append('description', document.getElementById('match-description').value);
        formData.append('image_url', document.getElementById('match-image').value);
        
        try {
            const response = await APIClient.createAdminMatch(formData);
            showSuccess('Match créé avec succès');
            modal.remove();
            await loadAdminMatchs();
        } catch (error) {
            showError('Erreur lors de la création du match: ' + error.message);
        }
    });
}

async function deleteMatch(matchId) {
    try {
        await APIClient.deleteAdminMatch(matchId);
        showSuccess('Match supprimé avec succès');
        await loadAdminMatchs();
    } catch (error) {
        showError('Erreur lors de la suppression: ' + error.message);
    }
}

/* ====== RESERVATIONS ====== */

function initReservations() {
    document.getElementById('res-status-filter').addEventListener('change', () => {
        loadAdminReservations();
    });
    
    document.getElementById('reservations-search').addEventListener('input', (e) => {
        filterReservationsTable(e.target.value);
    });
}

async function loadAdminReservations() {
    try {
        const filter = document.getElementById('res-status-filter').value;
        const response = await APIClient.getAdminReservations(
            filter ? { statut: filter } : {}
        );
        
        const reservations = response.data || [];
        
        const tbody = document.getElementById('reservations-table-body');
        tbody.innerHTML = '';
        
        if (reservations.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="empty-state">Aucune réservation</td></tr>';
            return;
        }
        
        reservations.forEach(res => {
            const tr = document.createElement('tr');
            const statusClass = getStatusBadgeClass(res.statut);
            
            // Récupérer les noms de l'utilisateur et du terrain
            const userName = (res.user && res.user.first_name) 
                ? `${res.user.first_name} ${res.user.last_name || ''}`.trim()
                : 'N/A';
            const terrainName = (res.terrain && res.terrain.nom) ? res.terrain.nom : 'N/A';
            
            tr.innerHTML = `
                <td>${userName}</td>
                <td>${terrainName}</td>
                <td>${formatDateShort(res.date_debut)}</td>
                <td>${formatDateShort(res.date_fin)}</td>
                <td>${formatPrice(res.prix_total)}</td>
                <td><span class="status-badge ${statusClass}">${translateStatus(res.statut)}</span></td>
                <td>
                    <div class="action-buttons">
                        <button class="btn btn-secondary btn-sm view-res-btn">Voir</button>
                        ${res.statut === 'en_attente' ? '<button class="btn btn-primary btn-sm confirm-res-btn">Confirmer</button>' : ''}
                    </div>
                </td>
            `;
            
            // Ajouter les event listeners aux boutons
            const viewBtn = tr.querySelector('.view-res-btn');
            if (viewBtn) {
                viewBtn.addEventListener('click', () => {
                    openReservationDetailModal(res);
                });
            }
            
            const confirmBtn = tr.querySelector('.confirm-res-btn');
            if (confirmBtn) {
                confirmBtn.addEventListener('click', async () => {
                    if (confirm(`Êtes-vous sûr de vouloir confirmer cette réservation? (${userName} - ${terrainName})`)) {
                        try {
                            await APIClient.confirmReservationAdmin(res.id);
                            showSuccess('Réservation confirmée!');
                            await loadAdminReservations();
                        } catch (error) {
                            showError('Erreur: ' + error.message);
                        }
                    }
                });
            }
            
            tbody.appendChild(tr);
        });
        
    } catch (error) {
        console.error('Error loading reservations:', error);
        showError('Erreur lors du chargement des réservations');
    }
}

function filterReservationsTable(query) {
    const rows = document.querySelectorAll('#reservations-table-body tr');
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(query.toLowerCase()) ? '' : 'none';
    });
}

/* ====== BILLETS ====== */

function initBillets() {
    document.getElementById('billets-search').addEventListener('input', (e) => {
        filterBilletsTable(e.target.value);
    });
}

async function loadAdminBillets() {
    try {
        console.log('[LOAD] Chargement des billets...');
        const response = await APIClient.getAdminTickets();
        console.log('[SUCCESS] Réponse des billets:', response);
        const billets = response.data || [];
        
        const tbody = document.getElementById('billets-table-body');
        tbody.innerHTML = '';
        
        if (billets.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="empty-state">Aucun billet</td></tr>';
            return;
        }
        
        billets.forEach(billet => {
            const tr = document.createElement('tr');
            const statusClass = getStatusBadgeClass(billet.statut);
            
            tr.innerHTML = `
                <td>${billet.numero_billet || 'N/A'}</td>
                <td>${billet.user?.username || 'N/A'}</td>
                <td>${formatPrice(billet.prix)}</td>
                <td><span class="status-badge ${statusClass}">${translateStatus(billet.statut)}</span></td>
                <td>${formatDateShort(billet.date_achat)}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn btn-secondary btn-sm view-billet-btn" data-billet-id="${billet.id}">Détails</button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(tr);
        });
        
        // Add event listeners
        document.querySelectorAll('.view-billet-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                // TODO: Implement ticket details view
                showInfo('Détails du billet à venir');
            });
        });
        
    } catch (error) {
        console.error('[ERROR] Erreur lors du chargement des billets:', error);
        console.error('   Détails:', error.message, error.response?.data || error.response?.text);
        showError('Erreur lors du chargement des billets');
    }
}

function filterBilletsTable(query) {
    const rows = document.querySelectorAll('#billets-table-body tr');
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(query.toLowerCase()) ? '' : 'none';
    });
}

/* ====== PAYMENTS ====== */

function initPayments() {
    document.getElementById('payment-method-filter').addEventListener('change', () => {
        loadAdminPayments();
    });
    
    document.getElementById('payment-status-filter').addEventListener('change', () => {
        loadAdminPayments();
    });
}

async function loadAdminPayments() {
    try {
        const method = document.getElementById('payment-method-filter').value;
        const status = document.getElementById('payment-status-filter').value;
        
        const filters = {};
        if (method) filters.methode = method;
        if (status) filters.statut = status;
        
        const response = await APIClient.getAdminPayments(filters);
        const payments = response.data || [];
        
        const tbody = document.getElementById('payments-table-body');
        tbody.innerHTML = '';
        
        if (payments.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="empty-state">Aucun paiement</td></tr>';
            return;
        }
        
        // Calculate totals
        let pendingTotal = 0;
        let completedTotal = 0;
        let totalPaymentCount = payments.length;
        
        payments.forEach(payment => {
            if (payment.statut === 'en_attente') {
                pendingTotal += parseFloat(payment.montant);
            } else if (payment.statut === 'complete') {
                completedTotal += parseFloat(payment.montant);
            }
            
            const tr = document.createElement('tr');
            const statusClass = getStatusBadgeClass(payment.statut);
            
            tr.innerHTML = `
                <td>${payment.reference}</td>
                <td>${payment.user?.username || 'N/A'}</td>
                <td>${formatPrice(payment.montant)}</td>
                <td>${translateCategory(payment.methode)}</td>
                <td><span class="status-badge ${statusClass}">${translateStatus(payment.statut)}</span></td>
                <td>${formatDateShort(payment.created_at)}</td>
                <td>
                    <button class="btn btn-secondary btn-sm view-payment-btn">Détails</button>
                </td>
            `;
            
            tbody.appendChild(tr);
        });
        
        // Update summaries
        document.getElementById('pending-total').textContent = formatPrice(pendingTotal);
        document.getElementById('completed-total').textContent = formatPrice(completedTotal);
        const totalPaymentsElement = document.getElementById('total-payments');
        if (totalPaymentsElement) {
            totalPaymentsElement.textContent = totalPaymentCount;
        }
        
        // Add event listeners to detail buttons
        document.querySelectorAll('.view-payment-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const row = e.target.closest('tr');
                const referenceCell = row.querySelector('td:first-child');
                const reference = referenceCell.textContent;
                
                // Find the payment data
                const payment = payments.find(p => p.reference === reference);
                if (payment) {
                    openPaymentDetailsModal(payment);
                }
            });
        });
        
    } catch (error) {
        console.error('Error loading payments:', error);
        showError('Erreur lors du chargement des paiements');
    }
}

function openPaymentDetailsModal(payment) {
    document.getElementById('payment-detail-reference').textContent = payment.reference || 'N/A';
    document.getElementById('payment-detail-user').textContent = payment.user?.username || 'N/A';
    document.getElementById('payment-detail-amount').textContent = formatPrice(payment.montant);
    document.getElementById('payment-detail-method').textContent = translateCategory(payment.methode);
    document.getElementById('payment-detail-status').textContent = translateStatus(payment.statut);
    document.getElementById('payment-detail-date').textContent = formatDateShort(payment.date_transaction) || 'N/A';
    
    document.getElementById('payment-details-modal').classList.remove('hidden');
}

function closePaymentDetailsModal() {
    document.getElementById('payment-details-modal').classList.add('hidden');
}

/* ====== FEEDBACKS ====== */

function initFeedbacks() {
    document.getElementById('feedback-status-filter').addEventListener('change', () => {
        loadAdminFeedbacks();
    });
    
    document.getElementById('feedback-category-filter').addEventListener('change', () => {
        loadAdminFeedbacks();
    });
}

async function loadAdminFeedbacks() {
    try {
        const status = document.getElementById('feedback-status-filter').value;
        const category = document.getElementById('feedback-category-filter').value;
        
        const filters = {};
        if (status) filters.statut = status;
        if (category) filters.categorie = category;
        
        const response = await APIClient.getAdminFeedbacks(filters);
        const feedbacks = response.data || [];
        
        const list = document.getElementById('feedbacks-admin-list');
        list.innerHTML = '';
        
        if (feedbacks.length === 0) {
            list.innerHTML = '<p class="empty-state">Aucun feedback</p>';
            // Update metrics
            const metricElement = document.getElementById('metric-feedbacks');
            if (metricElement) {
                metricElement.textContent = '0 feedbacks';
            }
            return;
        }
        
        // Calculate average rating
        const totalRating = feedbacks.reduce((sum, f) => sum + (f.note || 0), 0);
        const averageRating = (totalRating / feedbacks.length).toFixed(1);
        const stars = '⭐'.repeat(Math.round(averageRating));
        
        // Update metrics
        const metricElement = document.getElementById('metric-feedbacks');
        if (metricElement) {
            metricElement.textContent = `${feedbacks.length} feedbacks • ${averageRating}/5 ${stars}`;
        }
        
        feedbacks.forEach(feedback => {
            const item = createAdminFeedbackItem(feedback);
            list.appendChild(item);
        });
        
    } catch (error) {
        console.error('Error loading feedbacks:', error);
        showError('Erreur lors du chargement des feedbacks');
    }
}


function createAdminFeedbackItem(feedback) {
    const item = document.createElement('div');
    item.className = 'feedback-admin-item';
    
    const stars = '⭐'.repeat(feedback.note);
    const statusClass = getStatusBadgeClass(feedback.statut);
    
    // Build user name from first_name and last_name
    const userName = feedback.user 
        ? `${feedback.user.first_name || ''} ${feedback.user.last_name || ''}`.trim()
        : 'N/A';
    
    item.innerHTML = `
        <div class="feedback-admin-header">
            <div>
                <strong class="feedback-admin-title">${feedback.titre}</strong>
                <span class="feedback-admin-category">${translateCategory(feedback.categorie)}</span>
                <span class="feedback-admin-rating">${stars}</span>
            </div>
            <span class="status-badge ${statusClass}">${translateStatus(feedback.statut)}</span>
        </div>
        
        <div class="feedback-admin-content">
            <p>${feedback.contenu}</p>
            <small>Utilisateur: ${userName}</small>
        </div>
        
        ${feedback.reponse ? `
            <div class="feedback-admin-reply">
                <strong>Réponse:</strong>
                <p>${feedback.reponse}</p>
            </div>
        ` : ''}
        
        <div class="feedback-admin-actions">
            ${feedback.statut !== 'traité' ? `
                <button class="btn btn-primary btn-sm reply-feedback-btn">Répondre</button>
            ` : ''}
        </div>
    `;
    
    if (item.querySelector('.reply-feedback-btn')) {
        item.querySelector('.reply-feedback-btn').addEventListener('click', () => {
            openFeedbackReplyModal(feedback);
        });
    }
    
    return item;
}


/* ====== REPORTS ====== */

function initReports() {
    document.getElementById('report-period').addEventListener('change', () => {
        loadReports();
    });
    
    document.getElementById('export-report-btn').addEventListener('click', () => {
        exportReport();
    });
    
    // Load initial reports
    loadReports();
}

async function loadReports() {
    try {
        const period = document.getElementById('report-period').value;
        const response = await APIClient.getAdminReports(period);
        
        if (!response.success) {
            showError('Erreur lors du chargement des rapports');
            return;
        }
        
        const data = response.data;
        
        // === Revenue Report ===
        const revenueReport = document.getElementById('revenue-report');
        revenueReport.innerHTML = `
            <p><strong>Revenus totaux:</strong> ${formatPrice(data.revenue.total)}</p>
            <p><strong>Nombre de réservations:</strong> ${data.revenue.count}</p>
            <p><strong>Revenu moyen par réservation:</strong> ${formatPrice(data.revenue.average)}</p>
        `;
        
        // === Terrain Usage Report ===
        const terrainReport = document.getElementById('terrain-usage-report');
        let terrainHtml = '';
        
        if (data.terrain_usage.items.length > 0) {
            const topTerrain = data.terrain_usage.items[0];
            terrainHtml = `
                <p><strong>Terrain le plus utilisé:</strong> ${topTerrain.nom} (${topTerrain.reservations} réservations)</p>
                <p><strong>Taux d'utilisation moyen:</strong> ${Math.round(data.terrain_usage.avg_usage_rate)}%</p>
                <p><strong>Revenu moyen par terrain:</strong> ${formatPrice(data.terrain_usage.items.reduce((sum, t) => sum + t.revenue, 0) / data.terrain_usage.items.length)}</p>
            `;
        } else {
            terrainHtml = '<p>Aucune utilisation de terrain enregistrée pour cette période.</p>';
        }
        
        terrainReport.innerHTML = terrainHtml;
        
        // === User Stats Report ===
        const userReport = document.getElementById('user-stats-report');
        userReport.innerHTML = `
            <p><strong>Nouveaux utilisateurs:</strong> ${data.user_stats.new_users}</p>
            <p><strong>Utilisateurs actifs:</strong> ${data.user_stats.active_users}</p>
            <p><strong>Taux de rétention:</strong> ${Math.round(data.user_stats.retention_rate)}%</p>
        `;
        
    } catch (error) {
        console.error('Error loading reports:', error);
        showError('Erreur lors du chargement des rapports');
    }
}

function exportReport() {
    const period = document.getElementById('report-period').value;
    
    // Get current report data from DOM
    const revenue = document.getElementById('revenue-report').textContent;
    const terrain = document.getElementById('terrain-usage-report').textContent;
    const users = document.getElementById('user-stats-report').textContent;
    
    const csv = `Rapport SenStade - Période: ${period}
Date d'export: ${new Date().toLocaleString('fr-SN')}

=== REVENUS ===
${revenue}

=== UTILISATION DES TERRAINS ===
${terrain}

=== STATISTIQUES UTILISATEURS ===
${users}`;
    
    const blob = new Blob([csv], { type: 'text/csv; charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `rapport_${period}_${Date.now()}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    
    showSuccess('Rapport exporté!');
}

/* ====== MODALS ====== */

function initAdminModals() {
    // Close modals
    document.querySelectorAll('.modal-close').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal').classList.add('hidden');
        });
    });
    
    // Close on outside click
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.classList.add('hidden');
            }
        });
    });
    
    // Admin user form
    const adminUserForm = document.getElementById('admin-user-form');
    if (adminUserForm) {
        adminUserForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const email = document.getElementById('admin-email').value;
            const username = document.getElementById('admin-username').value;
            const role = document.getElementById('admin-role').value;
            
            try {
                await APIClient.createAdminUser({
                    email,
                    username,
                    role
                });
                
                showSuccess('Admin créé!');
                adminUserForm.reset();
                document.getElementById('admin-user-modal').classList.add('hidden');
                loadAdminUsers();
                
            } catch (error) {
                showError('Erreur: ' + error.message);
            }
        });
    }
    
    // Admin terrain form
    const adminTerrainForm = document.getElementById('admin-terrain-form');
    if (adminTerrainForm) {
        adminTerrainForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const nom = document.getElementById('admin-terrain-name').value;
            const description = document.getElementById('admin-terrain-description').value;
            const capacite = document.getElementById('admin-terrain-capacity').value;
            const prixParHeure = document.getElementById('admin-terrain-price').value;
            const localisation = document.getElementById('admin-terrain-location').value;
            const typeSurface = document.getElementById('admin-terrain-surface').value;
            const imageInput = document.getElementById('admin-terrain-image');
            
            try {
                // Créer FormData pour envoyer les données avec l'image
                const formData = new FormData();
                formData.append('nom', nom);
                formData.append('description', description);
                formData.append('capacite', capacite);
                formData.append('prix_par_heure', prixParHeure);
                formData.append('localisation', localisation);
                formData.append('type_surface', typeSurface);
                
                // Ajouter l'image si elle existe
                if (imageInput.files && imageInput.files[0]) {
                    formData.append('image', imageInput.files[0]);
                }
                
                // Vérifier si c'est une édition ou une création
                const terrainId = adminTerrainForm.dataset.terrainId;
                
                if (terrainId) {
                    // Édition
                    await APIClient.updateTerrainAdmin(terrainId, formData);
                    showSuccess('Terrain modifié!');
                } else {
                    // Création
                    await APIClient.createTerrainAdmin(formData);
                    showSuccess('Terrain créé!');
                }
                
                adminTerrainForm.reset();
                adminTerrainForm.dataset.terrainId = '';  // Réinitialiser l'ID
                document.getElementById('admin-terrain-modal').classList.add('hidden');
                loadAdminTerrains();
                
            } catch (error) {
                console.error('Terrain operation error:', error);
                showError(error.message || 'Erreur lors de l\'opération');
            }
        });
    }
    
    // Feedback reply form
    const feedbackReplyForm = document.getElementById('feedback-reply-form');
    if (feedbackReplyForm) {
        feedbackReplyForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const feedbackId = feedbackReplyForm.dataset.feedbackId;
            const reponse = document.getElementById('feedback-reply-text').value;
            
            try {
                await APIClient.replyToFeedback(feedbackId, reponse);
                // Mark feedback as read after reply
                await APIClient.markFeedbackAsRead(feedbackId);
                
                showSuccess('Réponse envoyée!');
                feedbackReplyForm.reset();
                document.getElementById('feedback-reply-modal').classList.add('hidden');
                loadAdminFeedbacks();
                
            } catch (error) {
                showError('Erreur: ' + error.message);
            }
        });
    }
}

function openAdminUserModal() {
    document.getElementById('admin-user-form').reset();
    document.getElementById('admin-user-modal').classList.remove('hidden');
}

function openAdminTerrainModal(terrain = null) {
    const form = document.getElementById('admin-terrain-form');
    const modal = document.getElementById('admin-terrain-modal');
    const title = modal.querySelector('h2');
    const submitBtn = form.querySelector('button[type="submit"]');
    
    if (terrain) {
        // MODE ÉDITION
        title.textContent = `Modifier le terrain - ${terrain.nom}`;
        submitBtn.textContent = 'Modifier';
        submitBtn.className = 'btn btn-success';  // Changer la couleur du bouton
        form.dataset.terrainId = terrain.id;  // Stocker l'ID pour la soumission
        
        // Remplir les champs
        document.getElementById('admin-terrain-name').value = terrain.nom;
        document.getElementById('admin-terrain-description').value = terrain.description || '';
        document.getElementById('admin-terrain-capacity').value = terrain.capacite;
        document.getElementById('admin-terrain-price').value = terrain.prix_par_heure;
        document.getElementById('admin-terrain-location').value = terrain.localisation;
        document.getElementById('admin-terrain-surface').value = terrain.type_surface;
    } else {
        // MODE CRÉATION
        title.textContent = 'Nouveau terrain';
        submitBtn.textContent = 'Créer';
        submitBtn.className = 'btn btn-primary';  // Réinitialiser la couleur
        form.dataset.terrainId = '';  // Réinitialiser l'ID
        form.reset();
    }
    
    modal.classList.remove('hidden');
}

function openFeedbackReplyModal(feedback) {
    const form = document.getElementById('feedback-reply-form');
    form.dataset.feedbackId = feedback.id;
    
    // Build user name from first_name and last_name
    const userName = feedback.user 
        ? `${feedback.user.first_name || ''} ${feedback.user.last_name || ''}`.trim()
        : 'N/A';
    
    const display = document.getElementById('feedback-display');
    display.innerHTML = `
        <div>
            <strong>${feedback.titre}</strong><br>
            <p>${feedback.contenu}</p>
            <small>De: ${userName}</small>
        </div>
    `;
    
    document.getElementById('feedback-reply-text').value = '';
    document.getElementById('feedback-reply-modal').classList.remove('hidden');
}

/**
 * Ouvrir la modal de détails d'une réservation
 */
function openReservationDetailModal(reservation) {
    const modal = document.getElementById('reservation-detail-modal');
    
    if (!modal) {
        createReservationDetailModal();
    }
    
    // Remplir les détails
    const userName = (reservation.user && reservation.user.first_name) 
        ? `${reservation.user.first_name} ${reservation.user.last_name || ''}`.trim()
        : 'N/A';
    const terrainName = (reservation.terrain && reservation.terrain.nom) ? reservation.terrain.nom : 'N/A';
    
    const detailsHtml = `
        <div class="form-section">
            <h2>Détails de la réservation #${reservation.id}</h2>
            
            <div class="form-group">
                <label>Utilisateur</label>
                <input type="text" value="${userName}" readonly>
            </div>
            
            <div class="form-group">
                <label>Email</label>
                <input type="text" value="${reservation.user?.email || 'N/A'}" readonly>
            </div>
            
            <div class="form-group">
                <label>Terrain</label>
                <input type="text" value="${terrainName}" readonly>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label>Date début</label>
                    <input type="text" value="${new Date(reservation.date_debut).toLocaleString('fr-FR')}" readonly>
                </div>
                <div class="form-group">
                    <label>Date fin</label>
                    <input type="text" value="${new Date(reservation.date_fin).toLocaleString('fr-FR')}" readonly>
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label>Nombre de personnes</label>
                    <input type="text" value="${reservation.nombre_personnes}" readonly>
                </div>
                <div class="form-group">
                    <label>Prix total</label>
                    <input type="text" value="${formatPrice(reservation.prix_total)}" readonly>
                </div>
            </div>
            
            <div class="form-group">
                <label>Statut</label>
                <input type="text" value="${translateStatus(reservation.statut)}" readonly style="background-color: ${reservation.statut === 'en_attente' ? '#fff3cd' : '#d4edda'};">
            </div>
            
            <div class="form-group">
                <label>Notes</label>
                <textarea readonly>${reservation.notes || ''}</textarea>
            </div>
            
            <div class="form-group">
                <label>Créée le</label>
                <input type="text" value="${new Date(reservation.created_at).toLocaleString('fr-FR')}" readonly>
            </div>
            
            <div class="action-buttons" style="margin-top: 20px;">
                <button class="btn btn-secondary close-detail-modal" style="width: 100%;">Fermer</button>
            </div>
        </div>
    `;
    
    const detailContainer = document.getElementById('reservation-detail-content');
    detailContainer.innerHTML = detailsHtml;
    
    // Ajouter event listener au bouton fermer
    document.querySelector('.close-detail-modal').addEventListener('click', () => {
        modal.classList.add('hidden');
    });
    
    modal.classList.remove('hidden');
}

/**
 * Créer la modal de détails de réservation si elle n'existe pas
 */
function createReservationDetailModal() {
    let modal = document.getElementById('reservation-detail-modal');
    
    if (!modal) {
        modal = document.createElement('div');
        modal.id = 'reservation-detail-modal';
        modal.className = 'modal hidden';
        modal.innerHTML = `
            <div class="modal-content">
                <button class="modal-close">&times;</button>
                <div id="reservation-detail-content"></div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // Close event
        const closeBtn = modal.querySelector('.modal-close');
        closeBtn.addEventListener('click', () => {
            modal.classList.add('hidden');
        });
        
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.classList.add('hidden');
            }
        });
    }
}

// Close notification
document.addEventListener('click', (e) => {
    if (e.target.closest('.notification-close')) {
        document.getElementById('notification-toast').classList.add('hidden');
    }
});
