import Papa from 'papaparse';
import L from 'leaflet';
import Chart from 'chart.js/auto';

import propertiesCsvUrl from './properties_master.csv?url';
import precomputedCompsUrl from './precomputed_comps.csv?url';
import blueprintUrl from './Forward_Demand_DC_Blueprint.md?url';

// Global state
let properties = [];
let precomputedComps = {};
let selectedProperty = null;
let currentCompetitors = [];
let selectedCompetitor = null;

// Map instances
let activeView = 'clusters';
let hoverMarker = null;

const getValidImageUrl = (url) => {
    const fallback = 'https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=400&q=80';
    return url || fallback;
};

// Colors for performance tiers
let mainMap = null;
let modalMap = null;
let mainMapMarkers = [];
let modalMapMarkers = [];

// Chart instances
let chartWdInstance = null;
let chartWeInstance = null;

// Weight and limit values
let w_prox = 0.40;
let w_wd = 0.30;
let w_we = 0.30;
let max_comps = 10;

// Normalized weights
let n_prox = 0.40;
let n_wd = 0.30;
let n_we = 0.30;

// Initialize on page load
document.addEventListener("DOMContentLoaded", async () => {
    initTabs();
    initSliders();
    initModal();
    
    try {
        showLoader("Loading datasets...");
        await loadDatasets();
        
        showLoader("Initializing maps...");
        initMaps();
        
        showLoader("Populating properties...");
        populateSubjectSelector();
        
        // Initial computation
        calculateCompetitors();
        
        // Setup WebMCP Form Listener & Tools
        setupFormSubmitListener();
        initWebMCPTools();
        
        hideLoader();
        
        // Asynchronously load blueprint specification in background
        loadBlueprintSpec();
        
    } catch (error) {
        console.error("Initialization error:", error);
        showError(`Failed to load application data. Error: ${error.message || error}<br/><small style="font-family: monospace; font-size: 10px; display: block; margin-top: 10px; text-align: left; max-height: 100px; overflow-y: auto;">${error.stack || ''}</small>`);
    }
});

// Tab navigation handler
function initTabs() {
    const tabs = document.querySelectorAll(".tab-btn");
    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            tabs.forEach(t => t.classList.remove("active"));
            tab.classList.add("active");
            
            const target = tab.getAttribute("data-target");
            document.querySelectorAll(".tab-content").forEach(content => {
                content.classList.remove("active");
            });
            document.getElementById(target).classList.add("active");
            
            // Recalculate maps/charts layout when tabs are switched
            if (target === "analyzer") {
                if (mainMap) mainMap.invalidateSize();
                if (chartWdInstance) chartWdInstance.resize();
                if (chartWeInstance) chartWeInstance.resize();
            }
        });
    });
}

// Synchronize sliders and inputs
function initSliders() {
    const weights = [
        { slider: 'w_prox_slider', input: 'w_prox_val', valKey: 'w_prox' },
        { slider: 'w_wd_slider', input: 'w_wd_val', valKey: 'w_wd' },
        { slider: 'w_we_slider', input: 'w_we_val', valKey: 'w_we' },
        { slider: 'max_comps_slider', input: 'max_comps_val', valKey: 'max_comps', isInt: true }
    ];

    weights.forEach(item => {
        const slider = document.getElementById(item.slider);
        const input = document.getElementById(item.input);

        // Slider change
        slider.addEventListener("input", (e) => {
            let val = parseFloat(e.target.value);
            if (item.isInt) val = parseInt(val);
            input.value = item.isInt ? val : val.toFixed(2);
            updateWeightValue(item.valKey, val);
        });

        // Number input change
        input.addEventListener("change", (e) => {
            let val = parseFloat(e.target.value);
            if (isNaN(val)) val = item.valKey === 'max_comps' ? 10 : 0.30;
            
            // Clamp values
            if (item.isInt) {
                val = Math.max(1, Math.min(20, Math.round(val)));
            } else {
                val = Math.max(0.0, Math.min(1.0, val));
            }
            
            input.value = item.isInt ? val : val.toFixed(2);
            slider.value = val;
            updateWeightValue(item.valKey, val);
        });
    });
}

function updateWeightValue(key, val) {
    if (key === 'w_prox') w_prox = val;
    else if (key === 'w_wd') w_wd = val;
    else if (key === 'w_we') w_we = val;
    else if (key === 'max_comps') max_comps = val;

    normalizeWeights();
    calculateCompetitors();
}

function normalizeWeights() {
    const total = w_prox + w_wd + w_we;
    if (total > 0) {
        n_prox = w_prox / total;
        n_wd = w_wd / total;
        n_we = w_we / total;
    } else {
        n_prox = 0.40;
        n_wd = 0.30;
        n_we = 0.30;
    }

    // Update weight labels in UI
    document.getElementById("lbl_n_prox").textContent = (n_prox * 100).toFixed(0) + "%";
    document.getElementById("lbl_n_wd").textContent = (n_wd * 100).toFixed(0) + "%";
    document.getElementById("lbl_n_we").textContent = (n_we * 100).toFixed(0) + "%";
}

// Modal handling
function initModal() {
    const modal = document.getElementById("map-modal");
    const closeBtn = document.getElementById("modal-close");
    
    closeBtn.addEventListener("click", () => {
        modal.classList.remove("active");
    });
    
    // Close on overlay click
    modal.addEventListener("click", (e) => {
        if (e.target === modal) {
            modal.classList.remove("active");
        }
    });

    // Expand map triggers
    document.getElementById("expand-map-btn").addEventListener("click", () => {
        modal.classList.add("active");
        setTimeout(() => {
            if (modalMap) {
                modalMap.invalidateSize();
                syncModalMap();
            }
        }, 50);
    });
}

// Show/hide loading status
function showLoader(message) {
    document.getElementById("loader-message").textContent = message;
    document.getElementById("stlite-loader").style.display = "flex";
}

function hideLoader() {
    document.getElementById("stlite-loader").style.display = "none";
}

function showError(message) {
    document.getElementById("loader-message").innerHTML = `<span style="color: #ff453a;">${message}</span>`;
    document.getElementById("loader-fill").style.animation = "none";
    document.getElementById("loader-fill").style.backgroundColor = "#ff453a";
    document.getElementById("loader-fill").style.width = "100%";
}

// Load static CSV datasets
async function loadDatasets() {
    const parseCSV = (url) => {
        return new Promise((resolve, reject) => {
            Papa.parse(url, {
                download: true,
                header: true,
                dynamicTyping: true,
                skipEmptyLines: true,
                complete: (results) => resolve(results.data),
                error: (err) => reject(err)
            });
        });
    };

    const [propsData, compsData] = await Promise.all([
        parseCSV(propertiesCsvUrl),
        parseCSV(precomputedCompsUrl)
    ]);

    // Post-process properties (ensure booleans and exact numbers)
    properties = propsData.map(row => {
        // Handle boolean values explicitly
        row.is_extended_stay = (row.is_extended_stay === 'True' || row.is_extended_stay === 'true' || row.is_extended_stay === true);
        return row;
    });

    // Build drivetime lookup mapping
    precomputedComps = {};
    compsData.forEach(row => {
        precomputedComps[`${row.subject_id}_${row.competitor_id}`] = row.drivetime_mins;
    });
}

// Populate the Subject Selector Dropdown
function populateSubjectSelector() {
    const select = document.getElementById("subject-selector");
    select.innerHTML = '<option value="">-- Select a subject hotel --</option>';

    // Sort alphabetically by resolved_name
    const sortedProps = [...properties].sort((a, b) => a.resolved_name.localeCompare(b.resolved_name));
    
    sortedProps.forEach(prop => {
        const option = document.createElement("option");
        option.value = prop.property_id;
        option.textContent = prop.resolved_name;
        
        // Set Default Selection to "The Watergate Hotel"
        if (prop.resolved_name === "The Watergate Hotel") {
            option.selected = true;
            selectedProperty = prop;
        }
        
        select.appendChild(option);
    });

    select.addEventListener("change", (e) => {
        const propId = e.target.value;
        selectedProperty = properties.find(p => p.property_id === propId) || null;
        selectedCompetitor = null; // reset chart competitor
        calculateCompetitors();
    });
}

// Gating rules and Pearson correlation calculations
function calculateCompetitors() {
    if (!selectedProperty) {
        renderGeneralMarketView();
        return;
    }

    const subj = selectedProperty;
    const candidates = [];

    // Weekday/Weekend price trajectories
    const sub_wd_vec = [subj.price_wd_q1, subj.price_wd_q2, subj.price_wd_q3, subj.price_wd_q4];
    const sub_we_vec = [subj.price_we_q1, subj.price_we_q2, subj.price_we_q3, subj.price_we_q4];

    properties.forEach(cand => {
        if (cand.property_id === subj.property_id) return;

        // Gate 1: Haversine distance <= 6.0 miles
        const distMiles = haversineDistance(subj.latitude, subj.longitude, cand.latitude, cand.longitude);
        if (distMiles > 6.0) return;

        // Gate 2: Star rating parity within +/- 1.0 stars
        const starDiff = Math.abs(subj.star_rating - cand.star_rating);
        if (starDiff > 1.0) return;

        // Gate 3: Stay type matches
        if (subj.is_extended_stay !== cand.is_extended_stay) return;

        // Gate 4: Capacity within +/- 50%
        const capDiffRatio = Math.abs(subj.capacity - cand.capacity) / subj.capacity;
        if (capDiffRatio > 0.50) return;

        // Gate 5: Pearson correlation coefficients >= 0.0
        const cand_wd_vec = [cand.price_wd_q1, cand.price_wd_q2, cand.price_wd_q3, cand.price_wd_q4];
        const cand_we_vec = [cand.price_we_q1, cand.price_we_q2, cand.price_we_q3, cand.price_we_q4];

        const r_wd = pearsonCorrelation(sub_wd_vec, cand_wd_vec);
        const r_we = pearsonCorrelation(sub_we_vec, cand_we_vec);

        if (r_wd < 0.0 || r_we < 0.0) return;

        // Gate 6: Drivetime <= 15.0 minutes
        let drivetime = precomputedComps[`${subj.property_id}_${cand.property_id}`];
        if (drivetime === undefined || drivetime === null) {
            drivetime = calculateDrivetimeFallback(distMiles);
        }

        if (drivetime > 15.0) return;

        // Gate 7: Blended score
        const proximityScore = Math.max(0.0, 1.0 - (drivetime / 15.0));
        const compositeScore = (n_prox * proximityScore) + (n_wd * r_wd) + (n_we * r_we);

        candidates.push({
            ...cand,
            distance_miles: distMiles,
            drivetime_mins: drivetime,
            r_wd: r_wd,
            r_we: r_we,
            composite_score: compositeScore,
            prices_wd: cand_wd_vec,
            prices_we: cand_we_vec
        });
    });

    // Sort descending by score
    candidates.sort((a, b) => b.composite_score - a.composite_score);

    // Limit to max_comps
    currentCompetitors = candidates.slice(0, max_comps);

    // Update UI elements
    updateSubjectProfileCard();
    renderCompetitorFeed();
    updateMaps();
    initChartCompetitorSelector();
    updateCharts();
}

// Math Helpers
function haversineDistance(lat1, lon1, lat2, lon2) {
    const R = 3958.8; // Radius of the Earth in miles
    const phi1 = lat1 * Math.PI / 180;
    const phi2 = lat2 * Math.PI / 180;
    const deltaPhi = (lat2 - lat1) * Math.PI / 180;
    const deltaLambda = (lon2 - lon1) * Math.PI / 180;

    const a = Math.sin(deltaPhi / 2) * Math.sin(deltaPhi / 2) +
              Math.cos(phi1) * Math.cos(phi2) *
              Math.sin(deltaLambda / 2) * Math.sin(deltaLambda / 2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    return R * c;
}

function pearsonCorrelation(v1, v2) {
    const n = v1.length;
    if (n !== v2.length || n === 0) return 0.0;
    
    const mean1 = v1.reduce((sum, val) => sum + val, 0) / n;
    const mean2 = v2.reduce((sum, val) => sum + val, 0) / n;

    let num = 0;
    let den1 = 0;
    let den2 = 0;

    for (let i = 0; i < n; i++) {
        const d1 = v1[i] - mean1;
        const d2 = v2[i] - mean2;
        num += d1 * d2;
        den1 += d1 * d1;
        den2 += d2 * d2;
    }

    if (den1 === 0 || den2 === 0) return 0.0;
    return num / Math.sqrt(den1 * den2);
}

function calculateDrivetimeFallback(distMiles) {
    const drivetime = distMiles * 2.4 * 1.35 + 2.0;
    return Math.round(drivetime * 10) / 10;
}

function getRankBubble(rank) {
    const bubbles = {
        1: "❶", 2: "❷", 3: "❸", 4: "❹", 5: "❺",
        6: "❻", 7: "❼", 8: "❽", 9: "❾", 10: "❿",
        11: "⓫", 12: "⓬", 13: "⓭", 14: "⓮", 15: "⓯",
        16: "⓰", 17: "⓱", 18: "⓲", 19: "⓳", 20: "⓴"
    };
    return bubbles[rank] || `(${rank})`;
}

// UI Rendering
function updateSubjectProfileCard() {
    const cardContainer = document.getElementById("subject-profile-container");
    const subj = selectedProperty;

    if (!subj) {
        cardContainer.innerHTML = '';
        return;
    }

    // Build star rating
    let starsHtml = '★'.repeat(Math.floor(subj.star_rating));
    if (subj.star_rating % 1 !== 0) starsHtml += '½';

    const stayTypeStr = subj.is_extended_stay ? "EXTENDED STAY" : "STANDARD STAY";
    const badgeClass = subj.is_extended_stay ? "type-badge extended" : "type-badge standard";

    cardContainer.innerHTML = `
        <div class="glass-card">
            <div class="subject-image-container">
                <img src="${getValidImageUrl(subj.hero_image_url)}" onerror="this.onerror=null; this.src='https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=400&q=80';" class="subject-hero-image" decoding="async" />
            </div>
            <span class="${badgeClass}">
                ${stayTypeStr}
            </span>
            <h3 class="subject-name">${subj.resolved_name}</h3>
            <div class="subject-rating-row">
                <span class="stars">${starsHtml}</span>
                <span class="rating-info">${subj.review_score} / 5.0 (${subj.review_count.toLocaleString()} reviews)</span>
            </div>
            <div class="subject-profile-grid">
                <div>
                    <div class="profile-metric-label">CAPACITY</div>
                    <div class="profile-metric-value code">${subj.capacity} Rooms</div>
                </div>
                <div>
                    <div class="profile-metric-label">PRICE TIER</div>
                    <div class="profile-metric-value">${subj.price_tier}</div>
                </div>
                <div>
                    <div class="profile-metric-label">LATITUDE</div>
                    <div class="profile-metric-value code">${subj.latitude.toFixed(4)}°</div>
                </div>
                <div>
                    <div class="profile-metric-label">LONGITUDE</div>
                    <div class="profile-metric-value code">${subj.longitude.toFixed(4)}°</div>
                </div>
            </div>
            <div>
                <a href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(subj.resolved_name + ' Washington D.C.')}" target="_blank" class="btn-primary">
                    Search on Google Maps &nbsp;<span style="font-size: 9px;">↗</span>
                </a>
            </div>
        </div>
    `;
}

function renderCompetitorFeed() {
    const listContainer = document.getElementById("competitor-list-container");
    const rightColHeader = document.getElementById("right-col-header");
    
    rightColHeader.innerHTML = `Discovered Competitors List (${currentCompetitors.length} Properties)`;

    if (currentCompetitors.length === 0) {
        listContainer.innerHTML = `
            <div class="glass-card empty-state-card" style="margin-top: 10px;">
                <div class="empty-state-dots">
                    <div class="empty-state-dot-active"></div>
                    <div class="empty-state-dot-glow"></div>
                    <div class="empty-state-dot-active"></div>
                </div>
                <h4 class="empty-state-title">No Competitors Discovered</h4>
                <p class="empty-state-desc">
                    No competitors match the current gating criteria and weight combinations. Try loosening the capacity range or proximity parameters.
                </p>
            </div>
        `;
        return;
    }

    let listHtml = '';
    currentCompetitors.forEach((comp, idx) => {
        const rank = idx + 1;
        const score100 = (comp.composite_score * 100).toFixed(1);
        const uniqueId = `comp-item-${comp.property_id}`;
        
        listHtml += `
            <div class="accordion-item" id="${uniqueId}">
                <button class="accordion-header" onclick="toggleAccordion('${uniqueId}')">
                    <div class="accordion-header-left">
                        <span class="rank-bubble">${getRankBubble(rank)}</span>
                        <span>${comp.resolved_name}</span>
                    </div>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span class="accordion-score-badge">${score100}</span>
                        <span class="accordion-chevron">▼</span>
                    </div>
                </button>
                <div class="accordion-content">
                    <div class="accordion-content-inner">
                        <div class="competitor-info-card">
                            <img class="competitor-thumbnail" src="${getValidImageUrl(comp.hero_image_url)}" onerror="this.onerror=null; this.src='https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=400&q=80';" loading="lazy" decoding="async" />
                            <div class="competitor-metrics-grid">
                                <div class="metric-box">
                                    <div class="metric-label">DRIVETIME (DRIVE DISTANCE)</div>
                                    <div class="metric-value">${comp.drivetime_mins} min (${comp.distance_miles.toFixed(2)} mi)</div>
                                </div>
                                <div class="metric-box">
                                    <div class="metric-label">STAR RATING</div>
                                    <div class="metric-value gold">${comp.star_rating}★</div>
                                </div>
                                <div class="metric-box">
                                    <div class="metric-label">ROOM CAPACITY</div>
                                    <div class="metric-value">${comp.capacity}</div>
                                </div>
                                <div class="metric-box">
                                    <div class="metric-label">WEEKDAY CORRELATION</div>
                                    <div class="metric-value green">${comp.r_wd.toFixed(3)}</div>
                                </div>
                                <div class="metric-box">
                                    <div class="metric-label">WEEKEND CORRELATION</div>
                                    <div class="metric-value green">${comp.r_we.toFixed(3)}</div>
                                </div>
                            </div>
                        </div>
                        <a href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(comp.resolved_name + ' Washington D.C.')}" target="_blank" class="comp-ta-btn">
                            Search Competitor on Google Maps <span style="margin-left: 4px; font-size: 8px;">↗</span>
                        </a>
                    </div>
                </div>
            </div>
        `;
    });

    listContainer.innerHTML = listHtml;

    // Expand the first accordion item by default
    setTimeout(() => {
        const firstUniqueId = `comp-item-${currentCompetitors[0].property_id}`;
        const firstItem = document.getElementById(firstUniqueId);
        if (firstItem) {
            firstItem.classList.add("active");
            const content = firstItem.querySelector(".accordion-content");
            content.style.maxHeight = content.scrollHeight + "px";
        }
    }, 50);
}

// Global Accordion toggle function (bound to window)
window.toggleAccordion = function(itemId) {
    const item = document.getElementById(itemId);
    if (!item) return;

    const content = item.querySelector(".accordion-content");
    const isActive = item.classList.contains("active");

    if (isActive) {
        item.classList.remove("active");
        content.style.maxHeight = "0px";
    } else {
        item.classList.add("active");
        content.style.maxHeight = content.scrollHeight + "px";
    }
};

// Maps rendering
function initMaps() {
    // Main Panel Map
    mainMap = L.map('main-map', { 
        zoomControl: true, 
        attributionControl: false 
    }).setView([38.9072, -77.0369], 12);
    
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
        maxZoom: 20
    }).addTo(mainMap);

    // Modal Map
    modalMap = L.map('modal-map', { 
        zoomControl: true, 
        attributionControl: false 
    }).setView([38.9072, -77.0369], 12);
    
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
        maxZoom: 20
    }).addTo(modalMap);
}

function clearMapMarkers(markersArray, mapInstance) {
    markersArray.forEach(m => mapInstance.removeLayer(m));
    return [];
}

function updateMaps() {
    if (!selectedProperty) {
        renderGeneralMarketView();
        return;
    }

    // Update Main Map
    mainMapMarkers = clearMapMarkers(mainMapMarkers, mainMap);
    
    const subj = selectedProperty;
    mainMap.setView([subj.latitude, subj.longitude], 13);

    // 1. Plot subject pulsing marker
    const starsHtml = '★'.repeat(Math.floor(subj.star_rating)) + (subj.star_rating % 1 !== 0 ? '½' : '');
    const subjPopup = `
        <div class="map-popup-subject">
            <b>${subj.resolved_name}</b>
            Rating: ${starsHtml} (${subj.review_score})<br/>
            Capacity: ${subj.capacity} Rooms<br/>
            <i>[SUBJECT PROPERTY]</i>
        </div>
    `;

    const pulsingIcon = L.divIcon({
        className: 'pulsing-subject-marker',
        html: '<div class="pulsing-dot"></div>',
        iconSize: [18, 18],
        iconAnchor: [9, 9]
    });

    const subMarker = L.marker([subj.latitude, subj.longitude], { icon: pulsingIcon })
        .bindPopup(subjPopup)
        .addTo(mainMap);
    mainMapMarkers.push(subMarker);

    // 2. Plot competitor numbered markers
    currentCompetitors.forEach((comp, idx) => {
        const rank = idx + 1;
        const compPopup = `
            <div class="map-popup-subject">
                <b><span style="font-size: 15px; color: var(--accent-gold);">${getRankBubble(rank)}</span> ${comp.resolved_name}</b>
                Rating: ${'★'.repeat(Math.floor(comp.star_rating))} (${comp.review_score})<br/>
                Capacity: ${comp.capacity} Rooms<br/>
                Distance: ${comp.distance_miles.toFixed(2)} mi (${comp.drivetime_mins} min)<br/>
                <b>Score: <span style="font-size: 13px; color: #30d158; font-weight: 800;">${(comp.composite_score * 100).toFixed(1)}</span></b>
            </div>
        `;

        const competitorIcon = L.divIcon({
            className: 'numbered-competitor-pin-wrapper',
            html: `<div class="numbered-competitor-pin">${rank}</div>`,
            iconSize: [28, 28],
            iconAnchor: [14, 14]
        });

        const compMarker = L.marker([comp.latitude, comp.longitude], { icon: competitorIcon })
            .bindPopup(compPopup)
            .addTo(mainMap);
        mainMapMarkers.push(compMarker);
    });
}

function syncModalMap() {
    modalMapMarkers = clearMapMarkers(modalMapMarkers, modalMap);
    
    if (!selectedProperty) {
        // Plot all properties
        modalMap.setView([38.9072, -77.0369], 12);
        properties.forEach(row => {
            const popupHtml = `
                <div class="map-popup-subject">
                    <b>${row.resolved_name}</b>
                    Rating: ${'★'.repeat(Math.floor(row.star_rating))}<br/>
                    Capacity: ${row.capacity} Rooms<br/>
                    Price Tier: ${row.price_tier}<br/>
                    Stay: ${row.is_extended_stay ? 'Extended' : 'Standard'}
                </div>
            `;
            const m = L.circleMarker([row.latitude, row.longitude], {
                radius: 5,
                color: "#4F8AFF",
                fillColor: "#07080c",
                fillOpacity: 0.8,
                weight: 1.5
            }).bindPopup(popupHtml).addTo(modalMap);
            modalMapMarkers.push(m);
        });
        return;
    }

    const subj = selectedProperty;
    modalMap.setView([subj.latitude, subj.longitude], 13);

    // Pulse Subject
    const pulsingIcon = L.divIcon({
        className: 'pulsing-subject-marker',
        html: '<div class="pulsing-dot"></div>',
        iconSize: [18, 18],
        iconAnchor: [9, 9]
    });
    
    const starsHtml = '★'.repeat(Math.floor(subj.star_rating)) + (subj.star_rating % 1 !== 0 ? '½' : '');
    const subjPopup = `
        <div class="map-popup-subject">
            <b>${subj.resolved_name}</b>
            Rating: ${starsHtml} (${subj.review_score})<br/>
            Capacity: ${subj.capacity} Rooms<br/>
            <i>[SUBJECT PROPERTY]</i>
        </div>
    `;

    const subM = L.marker([subj.latitude, subj.longitude], { icon: pulsingIcon })
        .bindPopup(subjPopup)
        .addTo(modalMap);
    modalMapMarkers.push(subM);

    // Plot competitors
    currentCompetitors.forEach((comp, idx) => {
        const rank = idx + 1;
        const compPopup = `
            <div class="map-popup-subject">
                <b><span style="font-size: 15px; color: var(--accent-gold);">${getRankBubble(rank)}</span> ${comp.resolved_name}</b>
                Rating: ${'★'.repeat(Math.floor(comp.star_rating))} (${comp.review_score})<br/>
                Capacity: ${comp.capacity} Rooms<br/>
                Distance: ${comp.distance_miles.toFixed(2)} mi (${comp.drivetime_mins} min)<br/>
                <b>Score: <span style="font-size: 13px; color: #30d158; font-weight: 800;">${(comp.composite_score * 100).toFixed(1)}</span></b>
            </div>
        `;

        const competitorIcon = L.divIcon({
            className: 'numbered-competitor-pin-wrapper',
            html: `<div class="numbered-competitor-pin">${rank}</div>`,
            iconSize: [28, 28],
            iconAnchor: [14, 14]
        });

        const compM = L.marker([comp.latitude, comp.longitude], { icon: competitorIcon })
            .bindPopup(compPopup)
            .addTo(modalMap);
        modalMapMarkers.push(compM);
    });
}

function renderGeneralMarketView() {
    mainMapMarkers = clearMapMarkers(mainMapMarkers, mainMap);
    mainMap.setView([38.9072, -77.0369], 12);

    properties.forEach(row => {
        const popupHtml = `
            <div class="map-popup-subject">
                <b>${row.resolved_name}</b>
                Rating: ${'★'.repeat(Math.floor(row.star_rating))}<br/>
                Capacity: ${row.capacity} Rooms<br/>
                Price Tier: ${row.price_tier}<br/>
                Stay: ${row.is_extended_stay ? 'Extended' : 'Standard'}
            </div>
        `;

        const m = L.circleMarker([row.latitude, row.longitude], {
            radius: 5,
            color: "#4F8AFF",
            fill: true,
            fillColor: "#07080c",
            fillOpacity: 0.8,
            weight: 1.5
        }).bindPopup(popupHtml).addTo(mainMap);
        mainMapMarkers.push(m);
    });

    // Reset profile card, competitors list, charts to blank selector states
    document.getElementById("subject-profile-container").innerHTML = `
        <div class="glass-card empty-state-card">
            <div class="empty-state-dots">
                <div class="empty-state-dot-active"></div>
                <div class="empty-state-dot-glow"></div>
                <div class="empty-state-dot-active"></div>
            </div>
            <h4 class="empty-state-title">Select a Hotel to Begin Analysis</h4>
            <p class="empty-state-desc">
                Use the dropdown selector above to analyze lodging dynamics, drivetimes, and quarterly pricing correlations.
            </p>
        </div>
    `;

    document.getElementById("competitor-list-container").innerHTML = `
        <div class="glass-card empty-state-card">
            <h4 class="empty-state-title">Awaiting Hotel Selection</h4>
            <p class="empty-state-desc">Select a subject hotel on the left sidebar to generate the algorithmic competitor set.</p>
        </div>
    `;

    // Hide pricing selector and charts
    document.getElementById("chart-comparison-panel").style.display = "none";
}

// Chart.js updates
function initChartCompetitorSelector() {
    const container = document.getElementById("chart-competitor-selector-container");
    container.innerHTML = '';

    if (currentCompetitors.length === 0) {
        document.getElementById("chart-comparison-panel").style.display = "none";
        return;
    }

    document.getElementById("chart-comparison-panel").style.display = "block";

    const label = document.createElement("label");
    label.className = "form-label";
    label.textContent = "Select Competitor for Price Trajectory Comparison";
    container.appendChild(label);

    const selectContainer = document.createElement("div");
    selectContainer.className = "select-container";

    const select = document.createElement("select");
    select.className = "custom-select";

    currentCompetitors.forEach((comp, idx) => {
        const option = document.createElement("option");
        option.value = comp.property_id;
        option.textContent = `${getRankBubble(idx + 1)} ${comp.resolved_name} (Score: ${(comp.composite_score * 100).toFixed(1)})`;
        select.appendChild(option);
    });

    // Handle defaults
    if (!selectedCompetitor || !currentCompetitors.find(c => c.property_id === selectedCompetitor.property_id)) {
        selectedCompetitor = currentCompetitors[0];
    } else {
        select.value = selectedCompetitor.property_id;
    }

    select.addEventListener("change", (e) => {
        const compId = e.target.value;
        selectedCompetitor = currentCompetitors.find(c => c.property_id === compId);
        updateCharts();
    });

    selectContainer.appendChild(select);
    container.appendChild(selectContainer);
}

function updateCharts() {
    if (!selectedProperty || !selectedCompetitor) return;

    const subj = selectedProperty;
    const comp = selectedCompetitor;

    const quarters = ["Q1", "Q2", "Q3", "Q4"];
    const subjWd = [subj.price_wd_q1, subj.price_wd_q2, subj.price_wd_q3, subj.price_wd_q4];
    const compWd = comp.prices_wd;
    const subjWe = [subj.price_we_q1, subj.price_we_q2, subj.price_we_q3, subj.price_we_q4];
    const compWe = comp.prices_we;

    const buildChartData = (subjData, compData) => {
        return {
            labels: quarters,
            datasets: [
                {
                    label: "Subject",
                    data: subjData,
                    borderColor: '#4F8AFF',
                    backgroundColor: 'rgba(79, 138, 255, 0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: false,
                    pointBackgroundColor: '#4F8AFF',
                    pointRadius: 4
                },
                {
                    label: "Competitor",
                    data: compData,
                    borderColor: '#ff9f0a',
                    backgroundColor: 'rgba(255, 159, 10, 0.1)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    tension: 0.3,
                    fill: false,
                    pointBackgroundColor: '#ff9f0a',
                    pointRadius: 4
                }
            ]
        };
    };

    const buildChartOptions = (titleText) => {
        return {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: titleText,
                    color: '#000000',
                    font: {
                        family: 'Syne',
                        size: 13,
                        weight: '700'
                    },
                    padding: { bottom: 15 }
                },
                legend: {
                    position: 'top',
                    align: 'end',
                    labels: {
                        color: '#4A4A4A',
                        font: { family: 'Inter', size: 9 },
                        boxWidth: 12
                    }
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    backgroundColor: 'rgba(13, 17, 23, 0.95)',
                    titleColor: '#E6EDF3',
                    bodyColor: '#8B949E',
                    borderColor: 'rgba(48, 54, 61, 0.8)',
                    borderWidth: 1,
                    titleFont: { family: 'JetBrains Mono', size: 10 },
                    bodyFont: { family: 'JetBrains Mono', size: 10 }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(0, 0, 0, 0.06)', drawBorder: false },
                    ticks: { color: '#4A4A4A', font: { family: 'JetBrains Mono', size: 9 } }
                },
                y: {
                    grid: { color: 'rgba(0, 0, 0, 0.06)', drawBorder: false },
                    ticks: {
                        color: '#4A4A4A',
                        font: { family: 'JetBrains Mono', size: 9 },
                        callback: function(value) { return '$' + value; }
                    }
                }
            }
        };
    };

    // Weekday Chart
    if (chartWdInstance) chartWdInstance.destroy();
    const ctxWd = document.getElementById("chart-weekday").getContext("2d");
    chartWdInstance = new Chart(ctxWd, {
        type: 'line',
        data: buildChartData(subjWd, compWd),
        options: buildChartOptions(`Weekday Corporate: Subject vs ${comp.resolved_name}`)
    });

    // Weekend Chart
    if (chartWeInstance) chartWeInstance.destroy();
    const ctxWe = document.getElementById("chart-weekend").getContext("2d");
    chartWeInstance = new Chart(ctxWe, {
        type: 'line',
        data: buildChartData(subjWe, compWe),
        options: buildChartOptions(`Weekend Leisure: Subject vs ${comp.resolved_name}`)
    });
}

// Blueprint Markdown Loader and Splitter
async function loadBlueprintSpec() {
    const specContainer = document.getElementById("blueprint");
    if (!specContainer) return;

    try {
        const response = await fetch(blueprintUrl, { cache: 'no-store' });
        if (!response.ok) throw new Error("Specification file not found");
        
        const specContent = await response.text();
        const parts = specContent.split("<!-- BLOCK_");
        
        if (parts.length >= 6) {
            // Helper to extract all content after the first "-->" marker
            const getBlockContent = (part) => {
                const idx = part.indexOf("-->");
                return idx !== -1 ? part.substring(idx + 3) : part;
            };

            // Extracted blocks
            const styleHtml = parts[0];
            const headerHtml = getBlockContent(parts[1]);
            const sec1Html = getBlockContent(parts[2]);
            const sec2Html = getBlockContent(parts[3]);
            const sec3Html = getBlockContent(parts[4]);
            const sec4Html = getBlockContent(parts[5]);

            // Append style element to head if not already present
            if (!document.getElementById("spec-inline-styles")) {
                const styleEl = document.createElement("style");
                styleEl.id = "spec-inline-styles";
                const cleanStyle = styleHtml.replace(/<\/?style>/gi, "");
                styleEl.textContent = cleanStyle;
                document.head.appendChild(styleEl);
            }

            // Render Header at the top of blueprint tab
            document.getElementById("blueprint-header-container").innerHTML = headerHtml;

            // Render accordion contents
            document.getElementById("blueprint-sec1").innerHTML = sec1Html;
            document.getElementById("blueprint-sec2").innerHTML = sec2Html;
            document.getElementById("blueprint-sec3").innerHTML = sec3Html;
            document.getElementById("blueprint-sec4").innerHTML = sec4Html;
        } else {
            // Fallback: render whole spec if layout comments are missing
            document.getElementById("blueprint-header-container").innerHTML = `<pre style="white-space: pre-wrap; font-family: monospace; color: var(--text-body);">${specContent}</pre>`;
        }
    } catch (e) {
        console.error("Failed to load blueprint details:", e);
        document.getElementById("blueprint-header-container").innerHTML = '<p style="color: #ff453a; padding: 20px;">Failed to load system specifications document.</p>';
    }
}

/* ==========================================================================
   WebMCP AI Agent Tools & Form Interception
   ========================================================================== */
function setupFormSubmitListener() {
    const competitorsForm = document.getElementById('competitors-form');
    if (competitorsForm) {
        competitorsForm.addEventListener('submit', (e) => {
            e.preventDefault();
            
            const formData = new FormData(e.target);
            const subjectVal = formData.get('subject');
            if (subjectVal) {
                selectedProperty = properties.find(p => p.property_id === subjectVal) || null;
            }
            
            const valProx = parseFloat(formData.get('proximity_weight'));
            const valWd = parseFloat(formData.get('weekday_weight'));
            const valWe = parseFloat(formData.get('weekend_weight'));
            const valMax = parseInt(formData.get('max_competitors'));
            
            if (!isNaN(valProx)) w_prox = valProx;
            if (!isNaN(valWd)) w_wd = valWd;
            if (!isNaN(valWe)) w_we = valWe;
            if (!isNaN(valMax)) max_comps = valMax;
            
            // Sync UI values
            const proxSlider = document.getElementById('w_prox_slider');
            const proxVal = document.getElementById('w_prox_val');
            if (proxSlider) proxSlider.value = w_prox;
            if (proxVal) proxVal.value = w_prox.toFixed(2);
            
            const wdSlider = document.getElementById('w_wd_slider');
            const wdVal = document.getElementById('w_wd_val');
            if (wdSlider) wdSlider.value = w_wd;
            if (wdVal) wdVal.value = w_wd.toFixed(2);
            
            const weSlider = document.getElementById('w_we_slider');
            const weVal = document.getElementById('w_we_val');
            if (weSlider) weSlider.value = w_we;
            if (weVal) weVal.value = w_we.toFixed(2);
            
            const maxSlider = document.getElementById('max_comps_slider');
            const maxVal = document.getElementById('max_comps_val');
            if (maxSlider) maxSlider.value = max_comps;
            if (maxVal) maxVal.value = max_comps;
            
            normalizeWeights();
            calculateCompetitors();
            
            if (e.agentInvoked) {
                const summary = `Hotel competitor analysis updated. Subject: "${selectedProperty ? selectedProperty.resolved_name : 'None'}". Discovered ${currentCompetitors.length} competitors within 6 miles / 15 mins driving time. Top competitor is "${currentCompetitors[0] ? currentCompetitors[0].resolved_name : 'None'}" (blended score: ${(currentCompetitors[0] ? currentCompetitors[0].composite_score * 100 : 0).toFixed(1)}%).`;
                e.respondWith(Promise.resolve(summary));
            }
        });
    }
}

function initWebMCPTools() {
    if (!('modelContext' in navigator) || !('registerTool' in navigator.modelContext)) {
        console.log("WebMCP is not supported in this environment. AI tools not registered.");
        return;
    }

    console.log("Initializing WebMCP tools for Antigravity Hotel Competitors...");

    navigator.modelContext.registerTool({
        name: "get_hotel_competitors",
        description: "Get the current lodging competitor set analysis, including metrics like drivetime, star rating, capacity, and weekday/weekend price correlation.",
        inputSchema: { type: "object", properties: {} },
        execute() {
            if (!selectedProperty) {
                return { success: false, message: "No subject hotel selected yet." };
            }
            return {
                subject_hotel: {
                    id: selectedProperty.property_id,
                    name: selectedProperty.resolved_name,
                    star_rating: selectedProperty.star_rating,
                    capacity: selectedProperty.capacity,
                    price_tier: selectedProperty.price_tier,
                    latitude: selectedProperty.latitude,
                    longitude: selectedProperty.longitude
                },
                weights: {
                    proximity: n_prox,
                    weekday: n_wd,
                    weekend: n_we
                },
                max_competitors: max_comps,
                competitors: currentCompetitors.map((comp, idx) => ({
                    rank: idx + 1,
                    id: comp.property_id,
                    name: comp.resolved_name,
                    drivetime_mins: comp.drivetime_mins,
                    distance_miles: comp.distance_miles,
                    star_rating: comp.star_rating,
                    capacity: comp.capacity,
                    weekday_correlation: comp.r_wd,
                    weekend_correlation: comp.r_we,
                    composite_score: comp.composite_score
                }))
            };
        },
        annotations: { readOnlyHint: true }
    });
}
