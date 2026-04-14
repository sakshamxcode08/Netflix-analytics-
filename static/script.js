document.addEventListener("DOMContentLoaded", () => {
    
    // --- State Management ---
    const STATE = {
        currentView: 'dashboard-view',
        searchQuery: '',
        searchType: '',
        searchGenre: '',
        searchYearStart: 2000,
        searchYearEnd: 2024,
        currentPage: 1,
        watchlist: JSON.parse(localStorage.getItem('netflix_watchlist')) || []
    };

    // --- DOM Elements ---
    const els = {
        navItems: document.querySelectorAll('.nav-item'),
        views: document.querySelectorAll('.view-section'),
        filterContainer: document.getElementById('filter-container'),
        kpiContainer: document.getElementById('kpi-container'),
        insightsList: document.getElementById('insights-list'),
        catalogContainer: document.getElementById('catalog-container'),
        watchlistContainer: document.getElementById('watchlist-container'),
        paginationContainer: document.getElementById('pagination-container'),
        loadingOverlay: document.getElementById('loading-overlay'),
        refreshBtn: document.getElementById('refresh-data-btn'),
        searchInput: document.getElementById('global-search'),
        watchlistCount: document.getElementById('watchlist-count'),
        typeBtns: document.querySelectorAll('.type-btn'),
        genreFilter: document.getElementById('genre-filter'),
        yearStart: document.getElementById('year-start'),
        yearEnd: document.getElementById('year-end'),
        yearDisplay: document.getElementById('year-display'),
        applyFiltersBtn: document.getElementById('apply-filters-btn'),
        resultsCount: document.getElementById('current-results-count')
    };

    // Modal Elements
    const modal = {
        container: document.getElementById('details-modal'),
        closeBtn: document.querySelector('.close-modal'),
        type: document.getElementById('md-type'),
        title: document.getElementById('md-title'),
        year: document.getElementById('md-year'),
        duration: document.getElementById('md-duration'),
        rating: document.getElementById('md-rating'),
        desc: document.getElementById('md-desc'),
        cast: document.getElementById('md-cast'),
        director: document.getElementById('md-director'),
        genres: document.getElementById('md-genres'),
        watchlistBtn: document.getElementById('md-watchlist-btn'),
        playBtn: document.getElementById('md-play-btn'),
        recContainer: document.getElementById('recommendations-container'),
        recLoading: document.getElementById('rec-loading'),
        avgRating: document.getElementById('md-avg-rating'),
        reviewsList: document.getElementById('md-reviews-list')
    };

    let currentMovieInModal = null;

    // --- Initialization ---
    init();

    function init() {
        updateWatchlistBadge();
        loadDashboardData();
        setupEventListeners();
    }

    // --- Navigation & Views ---
    function switchView(targetId) {
        STATE.currentView = targetId;
        
        // Update Nav visual state
        els.navItems.forEach(nav => {
            if (nav.dataset.target === targetId) {
                nav.classList.add('active');
            } else {
                nav.classList.remove('active');
            }
        });

        // Toggle Views
        els.views.forEach(view => {
            view.style.display = view.id === targetId ? 'block' : 'none';
        });

        // Toggle Filters Sidebar Section (Only show on Explore)
        els.filterContainer.style.display = targetId === 'explore-view' ? 'block' : 'none';

        // Load specific view data
        if (targetId === 'explore-view' && els.catalogContainer.innerHTML.trim() === '') {
            performSearch(); // initial load
        } else if (targetId === 'watchlist-view') {
            renderWatchlist();
        }
    }

    // --- Data Loaders ---
    async function loadDashboardData() {
        showLoading(true);
        try {
            await Promise.all([
                fetchKpis(),
                fetchInsights(),
                fetchCharts()
            ]);
        } catch (err) {
            console.error("Dashboard init error:", err);
        } finally {
            showLoading(false);
        }
    }

    async function fetchKpis() {
        const res = await fetch('/api/dashboard/kpis');
        const data = await res.json();
        
        els.kpiContainer.innerHTML = '';
        const icons = ['fa-film', 'fa-tv', 'fa-clock', 'fa-calendar-alt', 'fa-tags'];
        let i = 0;
        for (const [key, val] of Object.entries(data)) {
            const icon = icons[i % icons.length];
            els.kpiContainer.innerHTML += `
                <div class="kpi-card">
                    <div class="kpi-title"><i class="fas ${icon}"></i> ${key}</div>
                    <div class="kpi-value">${val}</div>
                </div>
            `;
            i++;
        }
    }

    async function fetchInsights() {
        const res = await fetch('/api/dashboard/insights');
        const data = await res.json();
        
        els.insightsList.innerHTML = data.map(insight => `<li>${insight}</li>`).join('');
    }

    async function fetchCharts() {
        const res = await fetch('/api/dashboard/charts');
        const data = await res.json();
        
        if(data.growth_chart) Plotly.newPlot('growth-chart', data.growth_chart.data, data.growth_chart.layout, {responsive: true, displayModeBar: false});
        if(data.type_chart) Plotly.newPlot('type-chart', data.type_chart.data, data.type_chart.layout, {responsive: true, displayModeBar: false});
        if(data.genre_chart) Plotly.newPlot('genre-chart', data.genre_chart.data, data.genre_chart.layout, {responsive: true, displayModeBar: false});
        if(data.actors_chart) Plotly.newPlot('actor-chart', data.actors_chart.data, data.actors_chart.layout, {responsive: true, displayModeBar: false});
        if(data.duration_chart) Plotly.newPlot('duration-chart', data.duration_chart.data, data.duration_chart.layout, {responsive: true, displayModeBar: false});
    }

    // --- Search & Explore ---
    async function performSearch(page = 1) {
        STATE.currentPage = page;
        showLoading(true);

        const params = new URLSearchParams({
            q: STATE.searchQuery,
            type: STATE.searchType,
            genre: STATE.searchGenre,
            year_start: STATE.searchYearStart,
            year_end: STATE.searchYearEnd,
            page: STATE.currentPage,
            limit: 24
        });

        try {
            const res = await fetch(`/api/search?${params.toString()}`);
            const json = await res.json();

            if (json.error) throw new Error(json.error);

            renderCatalog(json.data, els.catalogContainer);
            renderPagination(json.pagination);
            els.resultsCount.innerText = json.pagination.total_results.toLocaleString();

        } catch (err) {
            console.error(err);
            els.catalogContainer.innerHTML = `<p style="color:red">Error loading results: ${err.message}</p>`;
        } finally {
            showLoading(false);
        }
    }

    function renderCatalog(items, container) {
        container.innerHTML = '';
        if (items.length === 0) {
            container.innerHTML = '<p class="text-center w-100" style="grid-column: 1/-1;">No titles found matching your criteria.</p>';
            return;
        }

        items.forEach(item => {
            const card = document.createElement('div');
            card.className = 'movie-card';
            
            // Encode the item data to string for the click handler
            const encodedItem = encodeURIComponent(JSON.stringify(item));

            card.innerHTML = `
                <div class="mc-poster" id="poster-${item.title.replace(/[^a-zA-Z0-9]/g, '')}" onclick="openModal('${encodedItem}')">
                    <span class="mc-type-badge">${item.type}</span>
                    <div class="poster-placeholder">
                        <i class="fas ${item.type === 'Movie' ? 'fa-film' : 'fa-tv'}"></i>
                    </div>
                    <div class="mc-preview-overlay">
                        <button class="btn-preview" onclick="event.stopPropagation(); window.playTrailer('${item.title.replace(/'/g, "\\'")}');"><i class="fas fa-play"></i> Preview</button>
                    </div>
                </div>
                <div class="mc-info" onclick="openModal('${encodedItem}')">
                    <div class="mc-title" title="${item.title}">${item.title}</div>
                    <div class="mc-meta">
                        <span>${item.release_year}</span>
                        <span>${item.duration}</span>
                        <span class="rating-badge">${item.rating}</span>
                    </div>
                </div>
            `;
            container.appendChild(card);
            
            // Fetch real poster dynamically
            fetchPoster(item.title, item.release_year, `poster-${item.title.replace(/[^a-zA-Z0-9]/g, '')}`);
        });
    }

    async function fetchPoster(title, year, containerId) {
        try {
            const res = await fetch(`/api/metadata?title=${encodeURIComponent(title)}&year=${year}`);
            if (!res.ok) return;
            const data = await res.json();
            
            if (data.Poster && data.Poster !== "N/A") {
                const container = document.getElementById(containerId);
                if (container) {
                    // Preload image
                    const img = new Image();
                    img.src = data.Poster;
                    img.className = "real-poster-img";
                    img.onload = () => {
                        const placeholder = container.querySelector('.poster-placeholder');
                        if (placeholder) placeholder.style.display = 'none';
                        container.appendChild(img);
                    };
                }
            }
        } catch (err) {
            console.error("Failed to fetch poster for:", title);
        }
    }

    function renderPagination(pageData) {
        const { current_page, total_pages } = pageData;
        els.paginationContainer.innerHTML = '';

        if (total_pages <= 1) return;

        const prevBtn = document.createElement('button');
        prevBtn.className = 'page-btn';
        prevBtn.innerHTML = '<i class="fas fa-chevron-left"></i> Prev';
        prevBtn.disabled = current_page === 1;
        prevBtn.onclick = () => performSearch(current_page - 1);
        els.paginationContainer.appendChild(prevBtn);

        const info = document.createElement('span');
        info.innerText = `Page ${current_page} of ${total_pages}`;
        info.style.color = 'var(--text-muted)';
        info.style.fontSize = '0.9rem';
        els.paginationContainer.appendChild(info);

        const nextBtn = document.createElement('button');
        nextBtn.className = 'page-btn';
        nextBtn.innerHTML = 'Next <i class="fas fa-chevron-right"></i>';
        nextBtn.disabled = current_page === total_pages;
        nextBtn.onclick = () => performSearch(current_page + 1);
        els.paginationContainer.appendChild(nextBtn);
    }

    // --- Modal & Recommendations ---
    window.openModal = function(encodedItem) {
        const item = JSON.parse(decodeURIComponent(encodedItem));
        currentMovieInModal = item;

        modal.title.innerText = item.title;
        modal.type.innerText = item.type; // Type is shown in the badge
        // Making the requested info more explicit
        modal.year.innerHTML = `<strong><i class="fas fa-calendar"></i> Upload/Release:</strong> ${item.release_year}`;
        modal.duration.innerHTML = `<strong><i class="fas fa-clock"></i> Duration:</strong> ${item.duration}`;
        modal.rating.innerHTML = `<strong><i class="fas fa-exclamation-triangle"></i> Content Rating:</strong> ${item.rating}`;
        modal.desc.innerText = item.description;
        modal.cast.innerText = item.cast || 'N/A';
        modal.director.innerText = item.director || 'N/A';
        modal.genres.innerText = item.listed_in;
        
        // Fetch Poster for Modal
        const heroEl = document.querySelector('.movie-details-hero');
        heroEl.style.backgroundImage = 'none'; // reset
        fetch(`/api/metadata?title=${encodeURIComponent(item.title)}&year=${item.release_year}`)
            .then(res => res.json())
            .then(data => {
                if (data.Poster && data.Poster !== "N/A") {
                    // Add an elegant gradient overlay on top of the poster
                    heroEl.style.backgroundImage = `linear-gradient(to right, rgba(20,20,20,1) 30%, rgba(20,20,20,0.4) 100%), url('${data.Poster}')`;
                    heroEl.style.backgroundSize = 'cover';
                    heroEl.style.backgroundPosition = 'center 20%';
                }
                
                // Also update IMDb Rating if we got it
                if (data.imdbRating && data.imdbRating !== "N/A") {
                    modal.avgRating.innerHTML = `<img src="https://upload.wikimedia.org/wikipedia/commons/6/98/IMDb_logo.svg" style="height:16px; margin-right:5px; vertical-align:middle;"> ${data.imdbRating} <span style="font-size: 0.9rem; color: #888;">(IMDb)</span>`;
                }
            })
            .catch(err => console.error(err));

        // Render Reviews and Ratings
        if (item.average_rating) {
            if (modal.avgRating.innerHTML === "") { // Don't override IMDb if it loaded super fast
                 modal.avgRating.innerText = `${item.average_rating} / 5.0`;
            }
        } else if (modal.avgRating.innerHTML === "") {
            modal.avgRating.innerText = "No Ratings";
        }

        if (item.user_reviews && Array.isArray(item.user_reviews)) {
            modal.reviewsList.innerHTML = item.user_reviews.map(r => `
                <div class="review-item">
                    <div class="review-user"><i class="fas fa-user-circle"></i> ${r.user}</div>
                    <div class="review-text">"${r.text}"</div>
                </div>
            `).join('');
        } else {
            modal.reviewsList.innerHTML = '<p class="text-muted">No reviews yet.</p>';
        }

        updateModalWatchlistBtn(item.title);
        
        modal.container.style.display = 'block';
        document.body.style.overflow = 'hidden'; // Prevent bg scrolling

        fetchRecommendations(item.title);
    };

    async function fetchRecommendations(title) {
        modal.recContainer.innerHTML = '';
        modal.recLoading.style.display = 'block';

        try {
            const res = await fetch(`/api/recommend?title=${encodeURIComponent(title)}`);
            const data = await res.json();
            
            modal.recLoading.style.display = 'none';

            if (data.error || !Array.isArray(data)) {
                modal.recContainer.innerHTML = '<p class="text-muted">No recommendations found.</p>';
                return;
            }

            data.forEach(rec => {
                const div = document.createElement('div');
                div.className = 'rec-card';
                // Pass encoded item to open nested modal
                const encodedRec = encodeURIComponent(JSON.stringify(rec));
                div.onclick = () => window.openModal(encodedRec);
                
                const recId = `rec-poster-${rec.title.replace(/[^a-zA-Z0-9]/g, '')}`;

                div.innerHTML = `
                    <div class="rec-poster-container" id="${recId}">
                         <div class="poster-placeholder"><i class="fas ${rec.type === 'Movie' ? 'fa-film' : 'fa-tv'}"></i></div>
                    </div>
                    <div class="rec-info-wrapper">
                        <div class="rec-title" title="${rec.title}">${rec.title}</div>
                        <div class="rec-score">${(rec.similarity_score * 100).toFixed(0)}% Match</div>
                        <div style="font-size:0.75rem; color:#888; margin-top:5px;">${rec.release_year} • ${rec.type}</div>
                    </div>
                `;
                modal.recContainer.appendChild(div);
                
                // Fetch poster dynamically
                fetchPoster(rec.title, rec.release_year, recId);
            });
        } catch (err) {
            modal.recLoading.style.display = 'none';
            console.error(err);
        }
    }

    // --- Watchlist Logic ---
    function isItemInWatchlist(title) {
        return STATE.watchlist.some(i => i.title === title);
    }

    function toggleWatchlist(item) {
        if (isItemInWatchlist(item.title)) {
            STATE.watchlist = STATE.watchlist.filter(i => i.title !== item.title);
        } else {
            STATE.watchlist.push(item);
        }
        localStorage.setItem('netflix_watchlist', JSON.stringify(STATE.watchlist));
        updateWatchlistBadge();
        updateModalWatchlistBtn(item.title);
        if (STATE.currentView === 'watchlist-view') {
            renderWatchlist();
        }
    }

    function updateModalWatchlistBtn(title) {
        if (isItemInWatchlist(title)) {
            modal.watchlistBtn.innerHTML = '<i class="fas fa-check"></i> Remove from Watchlist';
            modal.watchlistBtn.classList.replace('btn-primary', 'btn-secondary');
            modal.watchlistBtn.style.backgroundColor = '#333';
        } else {
            modal.watchlistBtn.innerHTML = '<i class="fas fa-plus"></i> Add to Watchlist';
            modal.watchlistBtn.classList.replace('btn-secondary', 'btn-primary');
            modal.watchlistBtn.style.backgroundColor = 'var(--netflix-red)';
        }
    }

    function updateWatchlistBadge() {
        els.watchlistCount.innerText = STATE.watchlist.length;
    }

    function renderWatchlist() {
        renderCatalog(STATE.watchlist, els.watchlistContainer);
    }

    // --- Helpers / Event Listeners ---
    function showLoading(show) {
        els.loadingOverlay.style.display = show ? 'flex' : 'none';
    }

    function setupEventListeners() {
        // Nav Links
        els.navItems.forEach(nav => {
            nav.addEventListener('click', (e) => {
                e.preventDefault();
                switchView(nav.dataset.target);
            });
        });

        // Global Search (Enter key)
        els.searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                STATE.searchQuery = els.searchInput.value;
                switchView('explore-view');
                performSearch(1);
            }
        });

        // Type Filter Toggles
        els.typeBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                els.typeBtns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                STATE.searchType = btn.dataset.type;
            });
        });

        // Year Slider logic
        // Ensure start <= end
        els.yearStart.addEventListener('input', () => {
            if (parseInt(els.yearStart.value) > parseInt(els.yearEnd.value)) {
                els.yearStart.value = els.yearEnd.value;
            }
            updateYearDisplay();
        });
        els.yearEnd.addEventListener('input', () => {
            if (parseInt(els.yearEnd.value) < parseInt(els.yearStart.value)) {
                els.yearEnd.value = els.yearStart.value;
            }
            updateYearDisplay();
        });

        function updateYearDisplay() {
            STATE.searchYearStart = parseInt(els.yearStart.value);
            STATE.searchYearEnd = parseInt(els.yearEnd.value);
            els.yearDisplay.innerText = `${STATE.searchYearStart} - ${STATE.searchYearEnd}`;
        }

        // Apply Filters Button
        els.applyFiltersBtn.addEventListener('click', () => {
            STATE.searchGenre = els.genreFilter.value;
            // Year and Type state are already tracked live
            performSearch(1);
        });
        
        // Download CSV Button
        const downloadBtn = document.getElementById('download-csv-btn');
        if (downloadBtn) {
            downloadBtn.addEventListener('click', () => {
                const params = new URLSearchParams({
                    q: STATE.searchQuery,
                    type: STATE.searchType,
                    genre: STATE.searchGenre,
                    year_start: STATE.searchYearStart,
                    year_end: STATE.searchYearEnd
                });
                // Simply redirecting the window location triggers a file download attachment
                window.location.href = `/api/download_search?${params.toString()}`;
            });
        }

        // Modal Close
        modal.closeBtn.onclick = () => {
            modal.container.style.display = 'none';
            document.body.style.overflow = 'auto';
        };
        window.onclick = (e) => {
            if (e.target === modal.container) {
                modal.container.style.display = 'none';
                document.body.style.overflow = 'auto';
            }
        };

        // Modal Watchlist Click
        modal.watchlistBtn.onclick = () => {
            if (currentMovieInModal) {
                toggleWatchlist(currentMovieInModal);
            }
        };

        // Global Play Trailer function
        window.playTrailer = function(title) {
            const overlay = document.createElement('div');
            overlay.className = 'video-overlay';
            // Simulating trailer with a Youtube Search embed mechanism mimicking a preview
            const searchQuery = encodeURIComponent(title + ' trailer');
            const embedSrc = `https://www.youtube.com/embed?listType=search&list=${searchQuery}&autoplay=1`;
            
            overlay.innerHTML = `
                <div class="close-video">&times;</div>
                <div class="video-container" style="position:relative;">
                    <iframe width="100%" height="100%" 
                        src="${embedSrc}" 
                        title="${title} Trailer Preview" frameborder="0" 
                        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                        allowfullscreen>
                    </iframe>
                    <div style="position:absolute; bottom:-40px; color:#aaa; font-size:0.9rem; text-align:center; width:100%;">
                        Trailer Preview for: <strong>${title}</strong>
                    </div>
                </div>
            `;
            document.body.appendChild(overlay);

            overlay.querySelector('.close-video').onclick = () => overlay.remove();
        };

        // Modal Play Click (Simulate Trailer)
        modal.playBtn.onclick = () => {
            if (currentMovieInModal) {
                window.playTrailer(currentMovieInModal.title);
            }
        };

        // Surprise Me Button
        const surpriseBtn = document.getElementById('surprise-me-btn');
        if (surpriseBtn) {
            surpriseBtn.onclick = async () => {
                showLoading(true);
                try {
                    // Fetch all items from a broad search to pick a random one
                    // We just pick a random offset (e.g., page 1 to 50)
                    const randomPage = Math.floor(Math.random() * 50) + 1;
                    const res = await fetch(`/api/search?limit=24&page=${randomPage}`);
                    const json = await res.json();
                    
                    if (json.data && json.data.length > 0) {
                        const randomIdx = Math.floor(Math.random() * json.data.length);
                        const randomMovie = json.data[randomIdx];
                        // Open it 
                        const encoded = encodeURIComponent(JSON.stringify(randomMovie));
                        window.openModal(encoded);
                    } else {
                        alert("Could not find a random title right now.");
                    }
                } catch (err) {
                    console.error("Error fetching random title", err);
                } finally {
                    showLoading(false);
                }
            };
        }

        // Refresh Data Call
        els.refreshBtn.addEventListener('click', async () => {
            const confirmed = confirm("Forcing a cache refresh right now will reload the data from disk and rebuild the Machine Learning model. Proceed?");
            if (!confirmed) return;
            
            showLoading(true);
            try {
                await fetch('/api/refresh_data');
                // Reload dashboard
                await loadDashboardData();
                if (STATE.currentView === 'explore-view') {
                    performSearch(STATE.currentPage);
                }
                alert("Data and Models refreshed successfully.");
            } catch (err) {
                alert("Error refreshing data.");
            } finally {
                showLoading(false);
            }
        });
    }

});
