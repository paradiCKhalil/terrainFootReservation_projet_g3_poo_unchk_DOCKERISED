/**
 * Main Application Script
 * Gère l'interface utilisateur de la plateforme
 */

let currentUser = null;
let currentPage = 'dashboard';
let pendingReservationData = null;  // Réservation en attente de paiement
let conflictingReservationId = null;  // ID de la réservation en conflit qui existe déjà
let conflictingOldReservationId = null;  // ID de l'ancienne réservation qui doit passer en non_payée
let notificationPollInterval = null;  // Interval ID for polling notifications

/**
 * Badge Management Functions
 */
function showBadge(badgeId) {
    const badge = document.getElementById(badgeId);
    if (badge) badge.classList.remove('hidden');
}

function hideBadge(badgeId) {
    const badge = document.getElementById(badgeId);
    if (badge) badge.classList.add('hidden');
}

function updateBadgeCount(type, count) {
    const badgeId = `badge-user-${type}`;
    const badge = document.getElementById(badgeId);
    if (badge) {
        badge.textContent = count;
        if (count > 0) showBadge(badgeId);
        else hideBadge(badgeId);
    }
}

document.addEventListener('DOMContentLoaded', async () => {
    // Check authentication
    if (!SessionManager.isAuthenticated()) {
        window.location.href = '/index.html';
        return;
    }
    
    currentUser = SessionManager.getCurrentUser();
    
    // Update UI with user info
    updateUserGreeting();
    
    // Initialize navigation
    initNavigation();
    
    // Initialize pages
    initDashboard();
    initTerrains();
    initReservations();
    initPayments();
    initTickets();
    initTeams();
    initFeedback();
    
    // Initialize modals
    initModals();
    
    // Load initial data
    await loadDashboardData();
    
    // Show admin link if user is admin
    if (SessionManager.isAdmin()) {
        document.getElementById('admin-link').classList.remove('hidden');
    }
    
    // Initialize notification badges polling
    await loadNotificationCounts();
    notificationPollInterval = setInterval(async () => {
        await loadNotificationCounts();
    }, 30000); // Poll every 30 seconds
});

/**
 * Load notification counts from server
 */
async function loadNotificationCounts() {
    try {
        const response = await APIClient.get('/api/user/notification-counts');
        if (response.success) {
            updateBadgeCount('reservations', response.data.unread_reservations || 0);
            updateBadgeCount('tickets', response.data.unread_tickets || 0);
            updateBadgeCount('feedback', response.data.unread_feedbacks || 0);
        }
    } catch (error) {
        console.error('Error loading notification counts:', error);
    }
}

/**
 * Navigation
 */
function initNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    const sidebarLinks = document.querySelectorAll('.sidebar-link');
    
    // Combined link array
    const allLinks = [...navLinks];
    
    allLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            
            const page = link.dataset.page;
            if (!page) return;
            
            // Update active state
            allLinks.forEach(l => {
                if (l.dataset.page === page) {
                    l.classList.add('active');
                } else {
                    l.classList.remove('active');
                }
            });
            
            // Show page
            showPage(page);
            
            // Clear badge when tab is clicked
            if (page === 'reservations') {
                hideBadge('badge-user-reservations');
            } else if (page === 'tickets') {
                hideBadge('badge-user-tickets');
            } else if (page === 'feedback') {
                hideBadge('badge-user-feedback');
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
    document.getElementById('logout-link').addEventListener('click', (e) => {
        e.preventDefault();
        logout();
    });

    document.getElementById('profile-link').addEventListener('click', (e) => {
        e.preventDefault();
        openProfileModal();
    });
    
    document.getElementById('admin-link').addEventListener('click', (e) => {
        e.preventDefault();
        window.location.href = '/admin.html';
    });
}

/**
 * Show page
 */
function showPage(pageName) {
    currentPage = pageName;
    
    // Hide all pages
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    
    // Show selected page
    const page = document.getElementById(`${pageName}-page`);
    if (page) {
        page.classList.add('active');
        
        // Load data based on page
        if (pageName === 'terrains') {
            loadTerrains();
        } else if (pageName === 'reservations') {
            loadReservations();
        } else if (pageName === 'payments') {
            loadPayments();
        } else if (pageName === 'tickets') {
            loadTickets();
        } else if (pageName === 'teams') {
            loadTeams();
        } else if (pageName === 'feedback') {
            loadFeedbacks();
        }
    }
}

/**
 * Update user greeting
 */
function updateUserGreeting() {
    const greeting = document.getElementById('user-greeting');
    if (currentUser && greeting) {
        greeting.textContent = `<i class="fas fa-user"></i> ${currentUser.username}`;
    }
}

/**
 * Logout
 */
async function logout() {
    try {
        await APIClient.logout();
    } catch (error) {
        console.error('Logout error:', error);
    }
    
    SessionManager.logout();
    window.location.href = '/index.html';
}

/* ====== DASHBOARD ====== */

async function initDashboard() {
    // Quick action buttons
    document.getElementById('reserve-btn').addEventListener('click', (e) => {
        e.preventDefault();
        openReservationModal();
    });
    
    document.getElementById('buy-ticket-btn').addEventListener('click', (e) => {
        e.preventDefault();
        showPage('tickets');
    });
    
    document.getElementById('create-team-btn').addEventListener('click', (e) => {
        e.preventDefault();
        openTeamModal();
    });
}

async function loadDashboardData() {
    try {
        // Initialiser le hero slider
        await initHeroSlider();
        
        // Load statistics - avec gestion d'erreur individuelle
        let reservations = { data: [] };
        let tickets = { data: [] };
        let teams = { data: [] };
        let feedbacks = { data: [] };
        
        try {
            reservations = await APIClient.getUserReservations();
        } catch (error) {
            console.warn('Erreur lors du chargement des réservations:', error.message);
        }
        
        try {
            tickets = await APIClient.getUserTickets();
        } catch (error) {
            console.warn('Erreur lors du chargement des billets:', error.message);
        }
        
        try {
            teams = await APIClient.getUserTeams();
        } catch (error) {
            console.warn('Erreur lors du chargement des équipes:', error.message);
        }
        
        try {
            feedbacks = await APIClient.getUserFeedbacks();
        } catch (error) {
            console.warn('Erreur lors du chargement des feedbacks:', error.message);
        }
        
        // Update stats
        const activeReservations = reservations.data?.filter(r => 
            ['en_attente', 'confirmée'].includes(r.statut)
        ) || [];
        
        const setStatSafely = (id, value) => {
            const el = document.getElementById(id);
            if (el) el.textContent = value;
        };
        
        setStatSafely('stat-reservations', activeReservations.length);
        setStatSafely('stat-tickets', tickets.data?.length || 0);
        setStatSafely('stat-teams', teams.data?.length || 0);
        
        // Calculate spending
        let spending = 0;
        activeReservations.forEach(r => {
            spending += parseFloat(r.prix_total || 0);
        });
        setStatSafely('stat-spending', formatPrice(spending));
        
        // Activity list
        const activityList = document.getElementById('activity-list');
        if (activityList) {
            activityList.innerHTML = '';
            
            const activities = [
                ...activeReservations.map(r => ({
                    type: 'reservation',
                    text: `Réservation: ${r.terrain?.nom || 'Terrain'} - ${formatDateShort(r.date_debut)}`,
                    date: r.created_at
                })),
                ...tickets.data?.slice(0, 3).map(t => ({
                    type: 'ticket',
                    text: `Billet acheté - ${formatDateShort(t.created_at)}`,
                    date: t.created_at
                })) || []
            ].sort((a, b) => new Date(b.date) - new Date(a.date)).slice(0, 5);
            
            if (activities.length === 0) {
                activityList.innerHTML = '<p class="empty-state">Aucune activité pour le moment</p>';
            } else {
                activities.forEach(activity => {
                    const item = document.createElement('div');
                    item.className = 'activity-item';
                    item.innerHTML = `<p>${activity.text}</p>`;
                    activityList.appendChild(item);
                });
            }
        }
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        // Afficher un message moins agressif - les données partielles peuvent être affichées
        const activityList = document.getElementById('activity-list');
        if (activityList) {
            activityList.innerHTML = '<p class="empty-state">Erreur lors du chargement des activités</p>';
        }
    }
}

/* ====== TERRAINS ====== */

function initTerrains() {
    const searchInput = document.getElementById('terrain-search');
    searchInput.addEventListener('input', (e) => {
        filterTerrains(e.target.value);
    });
}

async function loadTerrains() {
    try {
        const response = await APIClient.getTerrains();
        const terrains = response.data || [];
        
        const grid = document.getElementById('terrains-grid');
        grid. innerHTML = '';
        
        if (terrains.length === 0) {
            grid.innerHTML = '<p class="empty-state">Aucun terrain disponible</p>';
            return;
        }
        
        terrains.forEach(terrain => {
            const card = createTerrainCard(terrain);
            grid.appendChild(card);
        });
        
    } catch (error) {
        console.error('Error loading terrains:', error);
        showError('Erreur lors du chargement des terrains');
    }
}

function createTerrainCard(terrain) {
    const card = document.createElement('div');
    card.className = 'terrain-card';
    card.style.cursor = 'pointer';
    
    // Afficher l'image réelle si disponible, sinon emoji
    const imageHtml = terrain.image_url ? 
        `<img src="${terrain.image_url}" alt="${terrain.nom}" style="width: 100%; height: 100%; object-fit: cover;">` :
        `<span><i class="fas fa-futbol"></i></span>`;
    
    card.innerHTML = `
        <div class="terrain-image">${imageHtml}</div>
        <div class="terrain-info">
            <h3>${terrain.nom}</h3>
            <p>${terrain.description || 'Terrain de haute qualité'}</p>
            <div class="terrain-price">${formatPrice(terrain.prix_par_heure)}/heure</div>
            <div class="terrain-actions">
                <button class="btn btn-secondary btn-sm view-btn">Détails</button>
                <button class="btn btn-primary btn-sm reserve-btn">Réserver</button>
            </div>
        </div>
    `;
    
    // Click on card to show details
    card.addEventListener('click', (e) => {
        // Ne pas déclencher si on clique sur un bouton
        if (!e.target.closest('button')) {
            showTerrainDetail(terrain);
        }
    });
    
    card.querySelector('.view-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        showTerrainDetail(terrain);
    });
    
    card.querySelector('.reserve-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        openReservationModal(terrain.id);
    });
    
    return card;
}

function filterTerrains(query) {
    const cards = document.querySelectorAll('.terrain-card');
    cards.forEach(card => {
        const text = card.textContent.toLowerCase();
        card.style.display = text.includes(query.toLowerCase()) ? '' : 'none';
    });
}

/* ========================================
   HERO SLIDER FUNCTIONALITY
   ======================================== */

let sliderState = {
    terrains: [],
    currentIndex: 0,
    autoPlayInterval: null
};

async function initHeroSlider() {
    try {
        const response = await APIClient.getTerrains();
        sliderState.terrains = response.data || [];
        
        if (sliderState.terrains.length === 0) {
            console.log('Aucun terrain disponible pour le slider');
            return;
        }
        
        // Initialiser le slider
        renderSliderSlides();
        renderSliderIndicators();
        setupSliderControls();
        startAutoPlay();
        
    } catch (error) {
        console.error('Erreur lors du chargement du slider:', error);
    }
}

function renderSliderSlides() {
    const wrapper = document.getElementById('slider-wrapper');
    if (!wrapper) return;
    
    wrapper.innerHTML = '';
    
    sliderState.terrains.forEach((terrain, index) => {
        const slide = document.createElement('div');
        slide.className = 'slider-slide';
        slide.innerHTML = `
            ${terrain.image_url ? `<img src="${terrain.image_url}" alt="${terrain.nom}" class="slider-slide-image">` : ''}
            <div class="slider-content">
                <h2>${terrain.nom}</h2>
                <p>${terrain.description || 'Terrain de haute qualité pour vos événements sportifs'}</p>
                <div class="slider-info">
                    <div class="slider-info-item">
                        <small>Prix</small>
                        <strong>${formatPrice(terrain.prix_par_heure)}/h</strong>
                    </div>
                    <div class="slider-info-item">
                        <small>Surface</small>
                        <strong>${terrain.surface || 'Standard'}</strong>
                    </div>
                </div>
                <div class="slider-cta">
                    <button class="btn btn-primary reserve-slider-btn" data-terrain-id="${terrain.id}">
                        <i class="fas fa-calendar-plus"></i> Réserver maintenant
                    </button>
                </div>
            </div>
        `;
        wrapper.appendChild(slide);
    });
    
    // Ajouter les event listeners aux boutons de réservation
    document.querySelectorAll('.reserve-slider-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const terrainId = btn.getAttribute('data-terrain-id');
            openReservationModal(parseInt(terrainId));
        });
    });
}

function renderSliderIndicators() {
    const indicatorsContainer = document.getElementById('slider-indicators');
    if (!indicatorsContainer) return;
    
    indicatorsContainer.innerHTML = '';
    
    sliderState.terrains.forEach((_, index) => {
        const dot = document.createElement('div');
        dot.className = `slider-dot ${index === 0 ? 'active' : ''}`;
        dot.addEventListener('click', () => goToSlide(index));
        indicatorsContainer.appendChild(dot);
    });
}

function setupSliderControls() {
    const prevBtn = document.getElementById('slider-prev');
    const nextBtn = document.getElementById('slider-next');
    
    if (prevBtn) {
        prevBtn.addEventListener('click', () => {
            sliderState.currentIndex = (sliderState.currentIndex - 1 + sliderState.terrains.length) % sliderState.terrains.length;
            updateSlider();
            resetAutoPlay();
        });
    }
    
    if (nextBtn) {
        nextBtn.addEventListener('click', () => {
            sliderState.currentIndex = (sliderState.currentIndex + 1) % sliderState.terrains.length;
            updateSlider();
            resetAutoPlay();
        });
    }
}

function goToSlide(index) {
    sliderState.currentIndex = index;
    updateSlider();
    resetAutoPlay();
}

function updateSlider() {
    const wrapper = document.getElementById('slider-wrapper');
    if (!wrapper) return;
    
    const offset = -sliderState.currentIndex * 100;
    wrapper.style.transform = `translateX(${offset}%)`;
    
    // Mettre à jour les indicateurs
    document.querySelectorAll('.slider-dot').forEach((dot, index) => {
        dot.classList.toggle('active', index === sliderState.currentIndex);
    });
}

function startAutoPlay() {
    if (sliderState.terrains.length <= 1) return;
    
    sliderState.autoPlayInterval = setInterval(() => {
        sliderState.currentIndex = (sliderState.currentIndex + 1) % sliderState.terrains.length;
        updateSlider();
    }, 5000); // Changer de slide toutes les 5 secondes
}

function resetAutoPlay() {
    clearInterval(sliderState.autoPlayInterval);
    startAutoPlay();
}

function calculateReservationPrice(terrainId, dateDebut, dateFin) {
    /**
     * Calcule le prix total d'une réservation par quart d'heure (15 minutes)
     * Tarification: prix_par_heure / 4 (pour chaque quart d'heure)
     */
    try {
        const terrainSelect = document.getElementById('res-terrain');
        if (terrainSelect && terrainSelect.selectedIndex >= 0) {
            const selectedOption = terrainSelect.options[terrainSelect.selectedIndex];
            const priceMatch = selectedOption.text.match(/(\d+[\.,]\d*)\s*XOF/i);
            
            if (priceMatch && dateDebut && dateFin) {
                const pricePerHour = parseFloat(priceMatch[1].replace(',', '.'));
                
                // Calculer les heures
                const start = new Date(dateDebut);
                const end = new Date(dateFin);
                const milliseconds = end - start;
                
                // Si le temps est négatif ou zéro, retourner 0
                if (milliseconds <= 0) {
                    return 0;
                }
                
                // Convertir en heures
                const hours = milliseconds / (1000 * 60 * 60);
                
                // Calculer le nombre de quarts d'heure et arrondir à l'entier supérieur
                const quarterHours = Math.ceil(hours * 4);
                
                // Prix par quart d'heure = prix_par_heure / 4
                const pricePerQuarterHour = pricePerHour / 4;
                
                return quarterHours * pricePerQuarterHour;
            }
        }
    } catch (e) {
        console.error('Erreur lors du calcul du prix:', e);
    }
    
    return 0;
}

/**
 * Update price estimate display in reservation modal
 */
function updatePriceEstimate() {
    const terrainId = document.getElementById('res-terrain').value;
    const dateDebut = document.getElementById('res-date-start').value;
    const dateFin = document.getElementById('res-date-end').value;
    const priceEstimateDiv = document.getElementById('price-estimate');
    
    if (priceEstimateDiv) {
        if (!terrainId || !dateDebut || !dateFin) {
            priceEstimateDiv.textContent = '-';
            return;
        }
        
        const totalPrice = calculateReservationPrice(terrainId, dateDebut, dateFin);
        
        // Bloquer les prix négatifs
        if (totalPrice < 0) {
            priceEstimateDiv.textContent = '-';
            return;
        }
        
        priceEstimateDiv.textContent = formatPrice(totalPrice);
    }
}

async function showTerrainDetail(terrain) {
    const modal = document.getElementById('terrain-modal');
    const detail = document.getElementById('terrain-detail');
    
    // Afficher l'image réelle si disponible, sinon emoji
    const imageHtml = terrain.image_url ? 
        `<img src="${terrain.image_url}" alt="${terrain.nom}" class="terrain-modal-image">` :
        `<div class="terrain-modal-image-placeholder"><i class="fas fa-futbol"></i></div>`;
    
    detail.innerHTML = `
        <div class="terrain-detail">
            ${imageHtml}
            
            <div class="detail-header">
                <h2>${terrain.nom}</h2>
                <div class="detail-price">${formatPrice(terrain.prix_par_heure)}<span>/heure</span></div>
            </div>
            
            <p class="detail-description">${terrain.description || 'Terrain de qualité'}</p>
            
            <div class="detail-grid">
                <div class="detail-item">
                    <div class="detail-label">
                        <span class="detail-icon"><i class="fas fa-square"></i></span>
                        Type de surface
                    </div>
                    <div class="detail-value">${translateCategory(terrain.type_surface)}</div>
                </div>
                
                <div class="detail-item">
                    <div class="detail-label">
                        <span class="detail-icon"><i class="fas fa-users"></i></span>
                        Capacité
                    </div>
                    <div class="detail-value">${terrain.capacite} personnes</div>
                </div>
                
                <div class="detail-item">
                    <div class="detail-label">
                        <span class="detail-icon"><i class="fas fa-map-marker-alt"></i></span>
                        Localisation
                    </div>
                    <div class="detail-value">${terrain.localisation}</div>
                </div>

                <div class="detail-item">
                    <div class="detail-label">
                        <span class="detail-icon"><i class="fas fa-calendar"></i></span>
                        Disponibilité
                    </div>
                    <div class="detail-value">À vérifier</div>
                </div>
            </div>
            
            <div class="detail-actions">
                <button class="btn btn-primary btn-lg" onclick="openReservationModal(${terrain.id})">
                    <i class="fas fa-calendar-alt"></i> Réserver ce terrain
                </button>
            </div>
        </div>
    `;
    
    modal.classList.remove('hidden');
}

/* ====== RESERVATIONS ====== */

function initReservations() {
    const filter = document.getElementById('reservation-filter');
    filter.addEventListener('change', () => {
        loadReservations();
    });
}

async function loadReservations() {
    try {
        const filterElement = document.getElementById('reservation-filter');
        const filter = filterElement ? filterElement.value : '';
        
        const response = await APIClient.getUserReservations(filter);
        const reservations = response.data || [];
        
        const list = document.getElementById('reservations-list');
        if (!list) {
            console.warn('Élément reservations-list non trouvé');
            return;
        }
        
        list.innerHTML = '';
        
        if (reservations.length === 0) {
            list.innerHTML = '<p class="empty-state">Aucune réservation pour le moment</p>';
            return;
        }
        
        reservations.forEach(res => {
            const item = createReservationItem(res);
            list.appendChild(item);
        });
        
    } catch (error) {
        console.error('Error loading reservations:', error);
        showError('Erreur lors du chargement des réservations');
    }
}

function createReservationItem(reservation) {
    const item = document.createElement('div');
    item.className = 'reservation-item';
    
    const statusClass = getStatusBadgeClass(reservation.statut);
    const terrainNom = reservation.terrain?.nom || (typeof reservation.terrain === 'string' ? reservation.terrain : 'N/A');
    const userName = reservation.user ? `${reservation.user.first_name} ${reservation.user.last_name}` : 'N/A';
    
    item.innerHTML = `
        <div class="reservation-header">
            <div>
                <div class="reservation-title">${terrainNom}</div>
                <div class="reservation-subtitle">Utilisateur: ${userName}</div>
            </div>
            <span class="status-badge ${statusClass}">${translateStatus(reservation.statut)}</span>
        </div>
        
        <div class="reservation-details">
            <div class="detail-item">
                <div class="detail-label">Date début</div>
                <div class="detail-value">${formatDate(reservation.date_debut)}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Date fin</div>
                <div class="detail-value">${formatDate(reservation.date_fin)}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Nombre de personnes</div>
                <div class="detail-value">${reservation.nombre_personnes || 1}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Prix total</div>
                <div class="detail-value">${formatPrice(reservation.prix_total)}</div>
            </div>
        </div>
        
        <div class="reservation-actions">
            ${reservation.statut === 'en_attente' ? `
                <button class="btn btn-primary btn-sm confirm-btn">Confirmer</button>
                <button class="btn btn-danger btn-sm cancel-btn">Annuler</button>
            ` : ''}
            ${reservation.statut === 'confirmee' ? `
                <button class="btn btn-danger btn-sm cancel-btn">Annuler</button>
            ` : ''}
            ${reservation.statut === 'payee' ? `
                <button class="btn btn-success btn-sm" disabled><i class="fas fa-check"></i> Payée et confirmée</button>
            ` : ''}
            ${reservation.statut === 'non_payee' ? `
                <button class="btn btn-warning btn-sm" disabled><i class="fas fa-times"></i> Non payée (dépassée)</button>
            ` : ''}
        </div>
    `;
    
    if (item.querySelector('.confirm-btn')) {
        item.querySelector('.confirm-btn').addEventListener('click', async () => {
            if (confirm('Confirmer cette réservation?')) {
                try {
                    await APIClient.confirmReservation(reservation.id);
                    showSuccess('Réservation confirmée!');
                    loadReservations();
                } catch (error) {
                    showError('Erreur: ' + error.message);
                }
            }
        });
    }
    
    if (item.querySelector('.cancel-btn')) {
        item.querySelector('.cancel-btn').addEventListener('click', async () => {
            if (confirm('Confirmer l\'annulation?')) {
                try {
                    await APIClient.cancelReservation(reservation.id);
                    showSuccess('Réservation annulée');
                    loadReservations();
                } catch (error) {
                    showError('Erreur: ' + error.message);
                }
            }
        });
    }
    
    return item;
}

/* ====== TICKETS ====== */

async function initTickets() {
    // Nothing specific needed
}

async function loadTickets() {
    try {
        console.log('[CHARGEMENT] Billets utilisateur...');
        const response = await APIClient.getUserTickets();
        console.log('[SUCCESS] Réponse des billets:', response);
        const tickets = response.data || [];
        
        const grid = document.getElementById('tickets-grid');
        grid.innerHTML = '';
        
        if (tickets.length === 0) {
            grid.innerHTML = '<p class="empty-state">Aucun billet pour le moment</p>';
            return;
        }
        
        tickets.forEach(ticket => {
            const card = createTicketCard(ticket);
            grid.appendChild(card);
        });
        
    } catch (error) {
        console.error('[ERROR] Erreur lors du chargement des billets:', error);
        console.error('   Détails:', error.message, error.response?.data || error.response?.text);
        showError('Erreur lors du chargement des billets');
    }
}

function createTicketCard(ticket) {
    const card = document.createElement('div');
    card.className = 'ticket-card';
    
    // Display QR code if available
    const qrImage = ticket.qr_code ? 
        `<img src="data:image/png;base64,${ticket.qr_code}" class="qr-image">` :
        '<div class="qr-image" style="display:flex;align-items:center;justify-content:center;">QR</div>';
    
    card.innerHTML = `
        <div class="ticket-header">
            <span class="ticket-number">N°${ticket.numero_billet}</span>
            <span class="ticket-status">${translateStatus(ticket.statut)}</span>
        </div>
        
        <div class="ticket-info">
            <div class="ticket-match">${ticket.billeterie?.nom || 'Match'}</div>
            <div class="ticket-details">
                <p>Tarif: ${formatPrice(ticket.billeterie?.prix)}</p>
                <p>Acheté: ${formatDateShort(ticket.date_achat)}</p>
            </div>
        </div>
        
        <div class="ticket-qr">
            ${qrImage}
            <p class="qr-instructions">Présentez ce QR code à l'entrée du stade</p>
        </div>
    `;
    
    return card;
}

/* ====== TEAMS ====== */

function initTeams() {
    document.getElementById('new-team-btn').addEventListener('click', () => {
        openTeamModal();
    });
}

async function loadTeams() {
    try {
        const response = await APIClient.getUserTeams();
        const teams = response.data || [];
        
        const list = document.getElementById('teams-list');
        list.innerHTML = '';
        
        if (teams.length === 0) {
            list.innerHTML = '<p class="empty-state">Vous n\'avez pas d\'équipe pour le moment</p>';
            return;
        }
        
        teams.forEach(team => {
            const card = createTeamCard(team);
            list.appendChild(card);
        });
        
    } catch (error) {
        console.error('Error loading teams:', error);
        showError('Erreur lors du chargement des équipes');
    }
}

function createTeamCard(team) {
    const card = document.createElement('div');
    card.className = 'team-card';
    
    card.innerHTML = `
        <div class="team-header">
            <div class="team-jersey" style="background-color: ${team.couleur_maillot};">
                ⚽
            </div>
            <div class="team-info">
                <h3>${team.nom}</h3>
                <span class="team-members">${team.nombre_membres} membres</span>
            </div>
        </div>
        
        <p>${team.description || 'Équipe de football'}</p>
        
        <div class="team-actions">
            <button class="btn btn-secondary btn-sm edit-btn">Modifier</button>
            <button class="btn btn-primary btn-sm reserve-group-btn">Réserver</button>
        </div>
    `;
    
    card.querySelector('.edit-btn').addEventListener('click', () => {
        openTeamModal(team);
    });
    
    card.querySelector('.reserve-group-btn').addEventListener('click', () => {
        // Open group reservation modal
        showPage('reservations');
    });
    
    return card;
}

/* ====== FEEDBACK ====== */

function initFeedback() {
    const form = document.getElementById('feedback-form');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const category = document.getElementById('feedback-category').value;
        const titre = document.getElementById('feedback-title').value;
        const contenu = document.getElementById('feedback-content').value;
        const note = document.querySelector('input[name="note"]:checked')?.value;
        
        if (!category || !titre || !contenu || !note) {
            showError('Veuillez remplir tous les champs');
            return;
        }
        
        try {
            await APIClient.createFeedback({
                categorie: category,
                titre,
                contenu,
                note: parseInt(note)
            });
            
            showSuccess('Feedback envoyé avec succès!');
            form.reset();
            
            // Reload feedbacks list
            await loadFeedbacks();
            
        } catch (error) {
            showError('Erreur: ' + error.message);
        }
    });
}

async function loadFeedbacks() {
    try {
        const response = await APIClient.getUserFeedbacks();
        const feedbacks = response.data || [];
        
        const list = document.getElementById('feedbacks-list');
        list.innerHTML = '';
        
        if (feedbacks.length === 0) {
            list.innerHTML = '<p class="empty-state">Aucun feedback pour le moment</p>';
            return;
        }
        
        feedbacks.forEach(feedback => {
            const item = createFeedbackItem(feedback);
            list.appendChild(item);
        });
        
    } catch (error) {
        console.error('Error loading feedbacks:', error);
        showError('Erreur lors du chargement des feedbacks');
    }
}

function createFeedbackItem(feedback) {
    const item = document.createElement('div');
    item.className = 'feedback-item';
    
    const stars = '⭐'.repeat(feedback.note);
    
    item.innerHTML = `
        <div class="feedback-header">
            <div>
                <strong>${feedback.titre}</strong>
                <span class="feedback-rating">${stars}</span>
            </div>
            <span class="status-badge ${getStatusBadgeClass(feedback.statut)}">
                ${translateStatus(feedback.statut)}
            </span>
        </div>
        
        <div class="feedback-content">${feedback.contenu}</div>
        
        ${feedback.reponse ? `
            <div class="feedback-reply">
                <strong>Réponse admin:</strong>
                <p>${feedback.reponse}</p>
            </div>
        ` : ''}
        
        <div class="feedback-meta">
            ${translateCategory(feedback.categorie)} • ${formatDate(feedback.created_at)}
        </div>
    `;
    
    return item;
}

/* ====== MODALS ====== */

function closeProfileModal() {
    const modal = document.getElementById('profile-modal');
    if (!modal) return;
    
    // Recrypter les données affichées à la fermeture du modal
    const emailElement = document.getElementById('profile-email');
    const phoneElement = document.getElementById('profile-phone');
    
    // Réinitialiser l'affichage avec les données originales (chiffrées)
    if (emailElement && currentUser) {
        // Appeler getCurrentUser() pour récupérer les données à nouveau
        APIClient.getCurrentUser()
            .then(response => {
                const user = response.user || currentUser;
                // Afficher les données chiffrées (sans les décrypter)
                emailElement.textContent = user.email || '-';
                emailElement.removeAttribute('data-decrypted');
                phoneElement.textContent = user.phone || '-';
                phoneElement.removeAttribute('data-decrypted');
            })
            .catch(error => {
                console.warn('Impossible de récupérer les données chiffrées:', error.message);
                // Fallback: afficher en mode chiffré de secours
                emailElement.textContent = '[Email crypté]';
                phoneElement.textContent = '[Téléphone crypté]';
            });
    }
    
    // Fermer le modal immédiatement
    modal.classList.add('hidden');
}

function initModals() {
    // Close modals with special handling for profile modal
    document.querySelectorAll('.modal-close').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const modal = e.target.closest('.modal');
            if (modal.id === 'profile-modal') {
                closeProfileModal();
            } else if (modal.id === 'payment-modal') {
                closePaymentModal();
            } else {
                modal.classList.add('hidden');
            }
        });
    });
    
    // Close on outside click
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                if (modal.id === 'profile-modal') {
                    closeProfileModal();
                } else if (modal.id === 'payment-modal') {
                    closePaymentModal();
                } else {
                    modal.classList.add('hidden');
                }
            }
        });
    });
    
    // Reservation form
    const resForm = document.getElementById('reservation-form');
    if (resForm) {
        // Add event listeners to update price estimate on change
        const priceUpdateElements = [
            document.getElementById('res-terrain'),
            document.getElementById('res-date-start'),
            document.getElementById('res-date-end')
        ];
        
        priceUpdateElements.forEach(element => {
            if (element) {
                element.addEventListener('change', updatePriceEstimate);
                element.addEventListener('input', updatePriceEstimate);
            }
        });
        
        // Initial price estimate update
        updatePriceEstimate();
        
        resForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const terrainId = document.getElementById('res-terrain').value;
            const dateDebut = document.getElementById('res-date-start').value;
            const dateFin = document.getElementById('res-date-end').value;
            const notes = document.getElementById('res-notes').value;
            
            if (!terrainId || !dateDebut || !dateFin) {
                showError('Veuillez remplir les champs requis');
                return;
            }
            
            try {
                const response = await APIClient.createReservation({
                    terrain_id: parseInt(terrainId),
                    date_debut: dateDebut,
                    date_fin: dateFin,
                    nombre_personnes: 1,
                    notes
                });
                
                // Vérifier s'il y a un conflit
                if (!response.success && response.conflict) {
                    // Sauvegarder les données de réservation tentée pour le paiement
                    const terrainName = document.getElementById('res-terrain').options[document.getElementById('res-terrain').selectedIndex].text;
                    pendingReservationData = {
                        terrain_id: parseInt(terrainId),
                        terrain_nom: response.conflict.terrain_nom || terrainName,
                        date_debut: dateDebut,
                        date_fin: dateFin,
                        nombre_personnes: response.conflict.nombre_personnes || 1,
                        notes: notes,
                        prix_total: response.conflict.prix_total || 0
                    };
                    
                    document.getElementById('reservation-modal').classList.add('hidden');
                    showReservationConflict(response.conflict, response.message);
                    return;
                }
                
                showSuccess('Réservation créée!');
                resForm.reset();
                document.getElementById('reservation-modal').classList.add('hidden');
                
                // Ouvrir la modale de paiement avec les infos de réservation
                if (response.data) {
                    openPaymentModalForReservation(response.data);
                }
                
                // Recharger les réservations
                loadReservations();
                
            } catch (error) {
                showError('Erreur: ' + error.message);
            }
        });
    }
    
    // Team form
    const teamForm = document.getElementById('team-form');
    if (teamForm) {
        teamForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const nom = document.getElementById('team-name').value;
            const description = document.getElementById('team-description').value;
            const nombreMembres = document.getElementById('team-members').value;
            const couleurMaillot = document.getElementById('team-jersey').value;
            
            if (!nom) {
                showError('Nom d\'équipe requis');
                return;
            }
            
            try {
                await APIClient.createTeam({
                    nom,
                    description,
                    nombre_membres: parseInt(nombreMembres),
                    couleur_maillot: couleurMaillot
                });
                
                showSuccess('Équipe créée!');
                teamForm.reset();
                document.getElementById('team-modal').classList.add('hidden');
                loadTeams();
                
            } catch (error) {
                showError('Erreur: ' + error.message);
            }
        });
    }
    
    // Profile modal initialization
    initProfileModal();
}

function initProfileModal() {
    // Profile tabs
    const profileTabs = document.querySelectorAll('.profile-tab');
    const tabContents = document.querySelectorAll('.profile-tab-content');
    
    profileTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const tabName = tab.dataset.tab;
            
            // Hide all tabs
            tabContents.forEach(content => {
                content.classList.remove('active');
            });
            
            // Remove active class from all tabs
            profileTabs.forEach(t => {
                t.classList.remove('active');
            });
            
            // Show selected tab
            document.getElementById(`profile-${tabName}-tab`).classList.add('active');
            tab.classList.add('active');
            
            // Charger les données déchiffrées pour les onglets d'édition email/phone
            if (tabName === 'edit') {
                const emailElement = document.getElementById('profile-email');
                const phoneElement = document.getElementById('profile-phone');
                
                // Pré-remplir les champs email/téléphone avec les données déchiffrées si disponibles
                if (emailElement && emailElement.dataset.decrypted) {
                    // Les données déchiffrées sont stockées dans le dataset
                }
                
                if (phoneElement && phoneElement.dataset.decrypted) {
                    // Les données déchiffrées sont stockées dans le dataset
                }
            }
        });
    });
    
    // Profile edit form - nom/prenom
    const profileEditForm = document.getElementById('profile-edit-form');
    if (profileEditForm) {
        profileEditForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const firstName = document.getElementById('edit-firstname').value.trim();
            const lastName = document.getElementById('edit-lastname').value.trim();
            
            if (!firstName && !lastName) {
                showError('Veuillez remplir au moins un champ');
                return;
            }
            
            try {
                const response = await APIClient.updateUserProfile({
                    first_name: firstName || null,
                    last_name: lastName || null
                });
                
                if (response.success) {
                    showSuccess(response.message);
                    // Refresh current user data
                    currentUser = response.user;
                    SessionManager.setCurrentUser(response.user);
                    // Charger les données mises à jour (en arrière-plan)
                    loadProfileData().catch(err => console.warn('Erreur lors du rechargement du profil:', err));
                    profileEditForm.reset();
                } else {
                    showError(response.message);
                }
            } catch (error) {
                showError('Erreur: ' + error.message);
            }
        });
    }
    
    // Email update form
    const emailForm = document.getElementById('profile-email-form');
    if (emailForm) {
        emailForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const newEmail = document.getElementById('edit-email').value.trim();
            const password = document.getElementById('edit-email-password').value;
            
            if (!newEmail || !password) {
                showError('Veuillez remplir tous les champs');
                return;
            }
            
            try {
                const response = await APIClient.updateUserEmail({
                    new_email: newEmail,
                    password
                });
                
                if (response.success) {
                    showSuccess(response.message);
                    currentUser = response.user;
                    SessionManager.setCurrentUser(response.user);
                    // Charger les données mises à jour (en arrière-plan)
                    loadProfileData().catch(err => console.warn('Erreur lors du rechargement du profil:', err));
                    emailForm.reset();
                } else {
                    showError(response.message);
                }
            } catch (error) {
                showError('Erreur: ' + error.message);
            }
        });
    }
    
    // Phone update form
    const phoneForm = document.getElementById('profile-phone-form');
    if (phoneForm) {
        phoneForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const newPhone = document.getElementById('edit-phone').value.trim();
            const password = document.getElementById('edit-phone-password').value;
            
            if (!newPhone || !password) {
                showError('Veuillez remplir tous les champs');
                return;
            }
            
            try {
                const response = await APIClient.updateUserPhone({
                    new_phone: newPhone,
                    password
                });
                
                if (response.success) {
                    showSuccess(response.message);
                    currentUser = response.user;
                    SessionManager.setCurrentUser(response.user);
                    // Charger les données mises à jour (en arrière-plan)
                    loadProfileData().catch(err => console.warn('Erreur lors du rechargement du profil:', err));
                    phoneForm.reset();
                } else {
                    showError(response.message);
                }
            } catch (error) {
                showError('Erreur: ' + error.message);
            }
        });
    }
    
    // Password change form
    const passwordForm = document.getElementById('profile-password-form');
    if (passwordForm) {
        passwordForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const currentPassword = document.getElementById('current-password').value;
            const newPassword = document.getElementById('new-password').value;
            const confirmPassword = document.getElementById('confirm-password').value;
            
            if (!currentPassword || !newPassword || !confirmPassword) {
                showError('Veuillez remplir tous les champs');
                return;
            }
            
            if (newPassword !== confirmPassword) {
                showError('Les mots de passe ne correspondent pas');
                return;
            }
            
            try {
                const response = await APIClient.updateUserPassword({
                    current_password: currentPassword,
                    new_password: newPassword
                });
                
                if (response.success) {
                    showSuccess(response.message);
                    passwordForm.reset();
                } else {
                    showError(response.message);
                }
            } catch (error) {
                showError('Erreur: ' + error.message);
            }
        });
    }
}

async function openProfileModal() {
    const modal = document.getElementById('profile-modal');
    
    if (!modal) {
        showError('Modal non trouvée');
        return;
    }
    
    // Ouvrir la modal immédiatement
    modal.classList.remove('hidden');
    
    // Reset to view tab
    const tabContents = document.querySelectorAll('.profile-tab-content');
    const tabs = document.querySelectorAll('.profile-tab');
    
    tabContents.forEach(tab => {
        tab.classList.remove('active');
    });
    
    tabs.forEach(tab => {
        tab.classList.remove('active');
    });
    
    const viewTab = document.getElementById('profile-view-tab');
    const viewTabBtn = document.querySelector('[data-tab="view"]');
    
    if (viewTab) viewTab.classList.add('active');
    if (viewTabBtn) viewTabBtn.classList.add('active');
    
    // Load data asynchronously (non-blocking)
    try {
        await loadProfileData();
    } catch (error) {
        console.error('Error loading profile data:', error);
    }
}

async function loadProfileData() {
    try {
        const response = await APIClient.getCurrentUser();
        const user = response.user || currentUser;
        
        // Update view tab
        const setElement = (id, value) => {
            const el = document.getElementById(id);
            if (el) el.textContent = value;
        };
        const setElementHTML = (id, html) => {
            const el = document.getElementById(id);
            if (el) el.innerHTML = html;
        };
        
        setElement('profile-firstname', user.first_name || '-');
        setElement('profile-lastname', user.last_name || '-');
        setElement('profile-username', user.username || '-');
        setElement('profile-role', user.role ? translateRole(user.role) : '-');
        
        if (user.created_at) {
            const date = new Date(user.created_at);
            setElement('profile-joined', date.toLocaleDateString('fr-FR'));
        } else {
            setElement('profile-joined', '-');
        }
        
        // Pre-fill edit form with current values
        const editFirstname = document.getElementById('edit-firstname');
        const editLastname = document.getElementById('edit-lastname');
        if (editFirstname) editFirstname.value = user.first_name || '';
        if (editLastname) editLastname.value = user.last_name || '';
        
        // Décrypter les données sensibles (email et phone) pour affichage
        // Traiter l'email
        if (user.email) {
            try {
                const emailResponse = await APIClient.decryptField(user.email);
                if (emailResponse.success && emailResponse.decrypted_value) {
                    const decryptedEmail = emailResponse.decrypted_value;
                    setElementHTML('profile-email', 
                        `${decryptedEmail} <span class="decrypt-badge"><i class="fas fa-lock-open"></i> DÉCHIFFRÉ</span>`);
                    const emailEl = document.getElementById('profile-email');
                    if (emailEl) emailEl.dataset.decrypted = decryptedEmail;
                } else {
                    // Si déchiffrement échoue, afficher quand même (données sécurisées au moins)
                    setElement('profile-email', '[Email crypté]');
                }
            } catch (error) {
                console.warn('Impossible de déchiffrer l\'email:', error.message);
                setElement('profile-email', '[Email crypté]');
            }
        } else {
            setElement('profile-email', '-');
        }
        
        // Traiter le phone
        if (user.phone) {
            try {
                const phoneResponse = await APIClient.decryptField(user.phone);
                if (phoneResponse.success && phoneResponse.decrypted_value) {
                    const decryptedPhone = phoneResponse.decrypted_value;
                    setElementHTML('profile-phone',
                        `${decryptedPhone} <span class="decrypt-badge"><i class="fas fa-lock-open"></i> DÉCHIFFRÉ</span>`);
                    const phoneEl = document.getElementById('profile-phone');
                    if (phoneEl) phoneEl.dataset.decrypted = decryptedPhone;
                } else {
                    setElement('profile-phone', '[Téléphone crypté]');
                }
            } catch (error) {
                console.warn('Impossible de déchiffrer le téléphone:', error.message);
                setElement('profile-phone', '[Téléphone crypté]');
            }
        } else {
            setElement('profile-phone', '-');
        }
        
    } catch (error) {
        console.error('Error loading profile:', error);
        // Afficher quand même les données même si on ne peut pas les déchiffrer
        setElement('profile-firstname', currentUser.first_name || '-');
        setElement('profile-lastname', currentUser.last_name || '-');
        setElement('profile-username', currentUser.username || '-');
        setElement('profile-email', '[Email crypté]');
        setElement('profile-phone', '[Téléphone crypté]');
        setElement('profile-role', currentUser.role ? translateRole(currentUser.role) : '-');
    }
}


async function openReservationModal(terrainId = null) {
    // Attendre que les terrains soient chargés
    await loadTerrainOptions();
    
    // Définir la date minimale à maintenant
    const now = new Date();
    const isoNow = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
    
    const dateStartInput = document.getElementById('res-date-start');
    const dateEndInput = document.getElementById('res-date-end');
    
    if (dateStartInput) {
        dateStartInput.min = isoNow;
        // Ajouter validation temps réel
        dateStartInput.addEventListener('change', validateReservationDates);
        dateStartInput.addEventListener('input', validateReservationDates);
    }
    
    if (dateEndInput) {
        dateEndInput.min = isoNow;
        // Ajouter validation temps réel
        dateEndInput.addEventListener('change', validateReservationDates);
        dateEndInput.addEventListener('input', validateReservationDates);
    }
    
    if (terrainId) {
        document.getElementById('res-terrain').value = terrainId;
        // Update price estimate after terrain is selected
        updatePriceEstimate();
    } else {
        // Reset price estimate
        const priceEstimateDiv = document.getElementById('price-estimate');
        if (priceEstimateDiv) {
            priceEstimateDiv.textContent = '-';
        }
    }
    
    document.getElementById('reservation-modal').classList.remove('hidden');
}

/**
 * Valider les dates de réservation
 * - Date de fin doit être supérieure à date de début
 * - Les deux doivent être dans le futur
 */
function validateReservationDates() {
    const dateStartInput = document.getElementById('res-date-start');
    const dateEndInput = document.getElementById('res-date-end');
    const submitBtn = document.querySelector('#reservation-form button[type="submit"]');
    
    if (!dateStartInput || !dateEndInput) return;
    
    const dateStart = new Date(dateStartInput.value);
    const dateEnd = new Date(dateEndInput.value);
    const now = new Date();
    
    let isValid = true;
    
    // Vérifier que les dates sont dans le futur
    if (dateStartInput.value && dateStart < now) {
        dateStartInput.classList.add('input-error');
        isValid = false;
    } else {
        dateStartInput.classList.remove('input-error');
    }
    
    // Vérifier que la date de fin est supérieure à la date de début
    if (dateStartInput.value && dateEndInput.value && dateEnd <= dateStart) {
        dateEndInput.classList.add('input-error');
        isValid = false;
    } else {
        dateEndInput.classList.remove('input-error');
    }
    
    // Désactiver le bouton Submit si les dates ne sont pas valides
    if (submitBtn) {
        submitBtn.disabled = !isValid || !document.getElementById('res-terrain').value;
    }
    
    // Met à jour le prix estimé
    updatePriceEstimate();
}

function openTeamModal(team = null) {
    const form = document.getElementById('team-form');
    
    if (team) {
        document.getElementById('team-name').value = team.nom;
        document.getElementById('team-description').value = team.description;
        document.getElementById('team-members').value = team.nombre_membres;
        document.getElementById('team-jersey').value = team.couleur_maillot;
    } else {
        form.reset();
    }
    
    document.getElementById('team-modal').classList.remove('hidden');
}

async function loadTerrainOptions() {
    try {
        const response = await APIClient.getTerrains();
        const terrains = response.data || [];
        
        const select = document.getElementById('res-terrain');
        select.innerHTML = '<option value="">Sélectionner un terrain</option>';
        
        terrains.forEach(terrain => {
            const option = document.createElement('option');
            option.value = terrain.id;
            // Afficher le prix par heure et sauvegarder aussi le prix
            option.textContent = `${terrain.nom} (${formatPrice(terrain.prix_par_heure)}/h)`;
            option.dataset.pricePerHour = terrain.prix_par_heure;
            select.appendChild(option);
        });
        
    } catch (error) {
        showError('Erreur lors du chargement des terrains');
    }
}

// Close notification on btn
document.addEventListener('click', (e) => {
    if (e.target.closest('.notification-close')) {
        document.getElementById('notification-toast').classList.add('hidden');
    }
});

/* ====== UTILITY FUNCTIONS ====== */

function formatPrice(price) {
    if (!price) return '0 FCFA';
    return new Intl.NumberFormat('fr-SN', {
        style: 'currency',
        currency: 'XOF'
    }).format(price);
}

function formatDate(dateString) {
    if (!dateString) return '-';
    try {
        const date = new Date(dateString);
        return date.toLocaleDateString('fr-FR', {
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch {
        return dateString;
    }
}

function formatDateShort(dateString) {
    if (!dateString) return '-';
    try {
        const date = new Date(dateString);
        return date.toLocaleDateString('fr-FR');
    } catch {
        return dateString;
    }
}

function translateRole(role) {
    const roleMap = {
        'USER': 'Utilisateur',
        'ADMIN_FULL': 'Admin Complet',
        'ADMIN_TERRAINS': 'Admin Terrains',
        'ADMIN_BILLETS': 'Admin Billets',
        'ADMIN_RESERVATIONS': 'Admin Réservations'
    };
    return roleMap[role] || role;
}

function translateStatus(status) {
    const statusMap = {
        'non_lu': 'Non lu',
        'lu': 'Lu',
        'traite': 'Traité',
        'repondu': 'Répondus',
        'en_attente': 'En attente',
        'confirmee': 'Confirmée',
        'payee': 'Payée',
        'non_payee': 'Non payée',
        'annulee': 'Annulée',
        'expiree': 'Expirée'
    };
    return statusMap[status] || status;
}

function translateCategory(category) {
    const categoryMap = {
        'terrain': '<i class="fas fa-square"></i> Qualité du terrain',
        'service': '<i class="fas fa-users"></i> Qualité du service',
        'paiement': '<i class="fas fa-credit-card"></i> Problème de paiement',
        'general': '<i class="fas fa-edit"></i> Feedback général',
        'autre': '❓ Autre'
    };
    return categoryMap[category] || category;
}

function getStatusBadgeClass(status) {
    const statusClasses = {
        'non_lu': 'status-orange',
        'lu': 'status-blue',
        'traite': 'status-green',
        'repondu': 'status-green',
        'complete': 'status-green',
        'pending': 'status-orange',
        'failed': 'status-red'
    };
    return statusClasses[status] || 'status-gray';
}

function showError(message) {
    const toast = document.getElementById('notification-toast');
    const messageEl = toast.querySelector('.notification-message');
    messageEl.textContent = `[ERREUR] ${message}`;
    toast.classList.remove('hidden');
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 4000);
}

function showSuccess(message) {
    const toast = document.getElementById('notification-toast');
    const messageEl = toast.querySelector('.notification-message');
    messageEl.textContent = `[SUCCÈS] ${message}`;
    toast.classList.remove('hidden');
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 4000);
}

function showInfo(message) {
    const toast = document.getElementById('notification-toast');
    const messageEl = toast.querySelector('.notification-message');
    messageEl.textContent = `ℹ️ ${message}`;
    toast.classList.remove('hidden');
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 4000);
}

/* ====== PAYMENTS ====== */

async function initPayments() {
    const paymentForm = document.getElementById('payment-form');
    const paymentFilter = document.getElementById('payment-filter');
    const paymentMethodInput = document.getElementById('payment-method');
    
    // Initialize payment method options (logos)
    const paymentMethodOptions = document.querySelectorAll('.payment-method-option');
    paymentMethodOptions.forEach(option => {
        option.addEventListener('click', () => {
            // Remove selected class from all options
            paymentMethodOptions.forEach(opt => opt.classList.remove('selected'));
            
            // Add selected class to clicked option
            option.classList.add('selected');
            
            // Set the hidden input value
            paymentMethodInput.value = option.dataset.method;
            
            // Check the radio button if it exists
            const radioButton = option.querySelector('input[type="radio"]');
            if (radioButton) {
                radioButton.checked = true;
            }
        });
    });
    
    if (paymentForm) {
        paymentForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            let reservationId = document.getElementById('payment-reservation-id').value;
            const method = document.getElementById('payment-method').value;
            
            if (!method) {
                showError('Veuillez sélectionner une méthode de paiement');
                return;
            }
            
            try {
                // Si c'est une réservation en attente (création nouvelle), créer d'abord la réservation
                if (reservationId === 'pending' && pendingReservationData) {
                    const resResponse = await APIClient.createReservation({
                        terrain_id: pendingReservationData.terrain_id,
                        date_debut: pendingReservationData.date_debut,
                        date_fin: pendingReservationData.date_fin,
                        nombre_personnes: pendingReservationData.nombre_personnes,
                        notes: pendingReservationData.notes
                    });
                    
                    if (!resResponse.success) {
                        showError('Erreur lors de la création de la réservation: ' + resResponse.message);
                        return;
                    }
                    
                    reservationId = resResponse.data.id;
                }
                
                // Obtenir le montant de la réservation
                const amount = parseFloat(document.getElementById('payment-amount').textContent.replace(/[^\d.,-]/g, '').replace(',', '.'));
                
                const response = await APIClient.post('/payments', {
                    montant: amount,
                    methode: method,
                    reservation_id: parseInt(reservationId),
                    conflicting_reservation_id: conflictingOldReservationId ? parseInt(conflictingOldReservationId) : null
                });
                
                showSuccess('Paiement créé! Référence: ' + response.data.reference_transaction);
                closePaymentModal();
                
                // Réinitialiser les données
                pendingReservationData = null;
                conflictingReservationId = null;
                conflictingOldReservationId = null;
                
                // Charger les paiements et réservations
                await loadPayments();
                
                // Naviguer vers les réservations pour voir le changement de statut
                setTimeout(() => {
                    showPage('reservations');
                    loadReservations();
                }, 500);
                
            } catch (error) {
                showError('Erreur: ' + error.message);
            }
        });
    }
    
    if (paymentFilter) {
        paymentFilter.addEventListener('change', () => {
            loadPayments();
        });
    }
}

async function loadPayments() {
    try {
        const filter = document.getElementById('payment-filter')?.value || '';
        const response = await APIClient.get('/payments/user/me' + (filter ? '?statut=' + filter : ''));
        const payments = response.data || [];
        
        const list = document.getElementById('payments-list');
        if (!list) return;
        
        list.innerHTML = '';
        
        if (payments.length === 0) {
            list.innerHTML = '<div class="empty-state"><i class="fas fa-inbox"></i> Aucun paiement pour le moment</div>';
            return;
        }
        
        // Calculate statistics
        let totalSpent = 0;
        let pendingCount = 0;
        
        payments.forEach(payment => {
            if (payment.statut === 'complete') {
                totalSpent += parseFloat(payment.montant);
            } else if (payment.statut === 'en_attente') {
                pendingCount++;
            }
            
            const item = createPaymentItem(payment);
            list.appendChild(item);
        });
        
        // Update statistics
        const totalSpentEl = document.getElementById('total-spent');
        const pendingCountEl = document.getElementById('pending-count');
        const totalCountEl = document.getElementById('total-count');
        
        if (totalSpentEl) totalSpentEl.textContent = formatPrice(totalSpent);
        if (pendingCountEl) pendingCountEl.textContent = pendingCount;
        if (totalCountEl) totalCountEl.textContent = payments.length;
        
    } catch (error) {
        console.error('Error loading payments:', error);
        showError('Erreur lors du chargement des paiements');
    }
}

function createPaymentItem(payment) {
    const item = document.createElement('div');
    item.className = 'payment-card';
    
    const statusClass = getPaymentStatusClass(payment.statut);
    const methodName = translatePaymentMethod(payment.methode);
    const methodIcon = getMethodIcon(payment.methode);
    const statusText = translatePaymentStatus(payment.statut);
    
    item.innerHTML = `
        <div class="payment-card-left">
            <div class="payment-method-icon">
                <img src="${methodIcon}" alt="${methodName}">
            </div>
            
            <div class="payment-details">
                <div class="payment-ref">${payment.reference_transaction}</div>
                <div class="payment-amount">${formatPrice(payment.montant)}</div>
                <div class="payment-meta">
                    <span><i class="fas fa-credit-card"></i> ${methodName}</span>
                    <span><i class="fas fa-calendar"></i> ${formatDate(payment.date_transaction)}</span>
                </div>
            </div>
        </div>
        
        <div class="payment-card-right">
            <span class="payment-status-badge ${statusClass}">${statusText}</span>
            ${payment.date_confirmation ? `<div class="payment-date"><i class="fas fa-check"></i> Confirmé</div>` : ''}
        </div>
    `;
    
    return item;
}

function getPaymentStatusClass(status) {
    const classes = {
        'en_attente': 'pending',
        'complete': 'complete',
        'echoue': 'failed',
        'remboursee': 'refunded'
    };
    return classes[status] || 'status-default';
}

function getMethodIcon(methode) {
    const icons = {
        'wave': '/assets/contents/uploads/logo/wave.webp',
        'orange_money': '/assets/contents/uploads/logo/OM.webp',
        'carte': '/assets/contents/uploads/logo/CARDPAY.webp'
    };
    return icons[methode] || '/assets/contents/uploads/logo/wave.webp';
}

function translatePaymentStatus(status) {
    const translations = {
        'en_attente': 'En attente',
        'complete': 'Complété',
        'echoue': 'Échoué',
        'remboursee': 'Remboursé'
    };
    return translations[status] || status;
}

function translatePaymentMethod(method) {
    const translations = {
        'wave': 'Wave Money',
        'orange_money': 'Orange Money',
        'carte': 'Carte bancaire'
    };
    return translations[method] || method;
}

function openPaymentModalForReservation(reservation) {
    // Si on vient d'un conflit, on n'a pas encore d'ID de réservation
    const reservationId = reservation.id || 'pending';
    document.getElementById('payment-reservation-id').value = reservationId;
    document.getElementById('payment-reservation-info').textContent = `Terrain: ${reservation.terrain_nom || 'N/A'} (${formatDate(reservation.date_debut)} - ${formatDate(reservation.date_fin)})`;
    document.getElementById('payment-amount').textContent = formatPrice(reservation.prix_total);
    document.getElementById('payment-method').value = '';
    
    document.getElementById('payment-modal').classList.remove('hidden');
}

function closePaymentModal() {
    document.getElementById('payment-modal').classList.add('hidden');
    document.getElementById('payment-form').reset();
    
    // Reset payment method selection
    document.querySelectorAll('.payment-method-option').forEach(option => {
        option.classList.remove('selected');
    });
}

function showReservationConflict(conflict, message) {
    const terrain_nom = conflict.terrain_nom || 'N/A';
    const statut = conflict.statut || 'en_attente';
    
    // Stocker l'ID de la réservation en conflit
    conflictingReservationId = conflict.id;
            conflictingOldReservationId = conflict.id;  // Sauvegarder pour le paiement
    
    if (statut === 'en_attente') {
        // Réservation en attente: proposer de payer
        content = `
            <div style="text-align: center;">
                <h2>⚠️ Réservation en attente détectée</h2>
                <p>Une réservation pour <strong>${terrain_nom}</strong> existe déjà pour cette période et est en statut <strong>En attente</strong>.</p>
                <p>Vous pouvez payer maintenant pour verrouiller votre réservation!</p>
                <div style="margin-top: 20px;">
                    <button class="btn btn-primary" onclick="handlePayExistingReservation(${conflict.id})">
                        <i class="fas fa-credit-card"></i> Payer maintenant
                    </button>
                    <button class="btn btn-secondary" onclick="closeConflictModal()">
                        Retour
                    </button>
                </div>
            </div>
        `;
    } else {
        // Réservation payée ou confirmée: indisponible
        content = `
            <div style="text-align: center;">
                <h2><i class="fas fa-times"></i> Terrain indisponible</h2>
                <p><strong>${terrain_nom}</strong> est indisponible pour cette période.</p>
                <p>Veuillez choisir une autre période ou un autre terrain.</p>
                <button class="btn btn-secondary" onclick="closeConflictModal()" style="margin-top: 20px;">
                    Retour
                </button>
            </div>
        `;
    }
    
    document.getElementById('conflict-content').innerHTML = content;
    document.getElementById('reservation-conflict-modal').classList.remove('hidden');
}

function closeConflictModal() {
    document.getElementById('reservation-conflict-modal').classList.add('hidden');
}

async function handlePayExistingReservation(reservationId) {
    closeConflictModal();
    
    // Créer la réservation de l'utilisateur d'abord
    if (pendingReservationData) {
        try {
            const resResponse = await APIClient.createReservation({
                terrain_id: pendingReservationData.terrain_id,
                date_debut: pendingReservationData.date_debut,
                date_fin: pendingReservationData.date_fin,
                nombre_personnes: pendingReservationData.nombre_personnes,
                notes: pendingReservationData.notes || ''
            });
            
            if (!resResponse.success) {
                showError('Erreur lors de la création de la réservation: ' + (resResponse.message || ''));
                return;
            }
            
            // Stocker l'ID de la nouvelle réservation créée
            const newReservationId = resResponse.data.id;
            
            // Ouvrir le modal de paiement avec les données de la nouvelle réservation
            const paymentData = {
                id: newReservationId,  // ID de la NOUVELLE réservation de l'utilisateur
                terrain_nom: pendingReservationData.terrain_nom,
                date_debut: pendingReservationData.date_debut,
                date_fin: pendingReservationData.date_fin,
                nombre_personnes: pendingReservationData.nombre_personnes,
                prix_total: pendingReservationData.prix_total
            };
            
            openPaymentModalForReservation(paymentData);
            
        } catch (error) {
            showError('Erreur: ' + error.message);
        }
    }
}
