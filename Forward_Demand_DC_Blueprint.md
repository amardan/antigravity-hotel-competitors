<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Syne:wght@500;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');

    :root {
        --hybrid-bg: #FFFFFF;
        --hybrid-surface: rgba(0, 0, 0, 0.02);
        --hybrid-border: rgba(0, 0, 0, 0.06);
        --hybrid-border-hover: rgba(0, 0, 0, 0.15);
        --accent-blue: #000000;
        --accent-blue-container: rgba(0, 0, 0, 0.05);
        --accent-gold: #666666;
        --accent-purple: #000000;
        --accent-purple-container: rgba(0, 0, 0, 0.05);
        --text-title: #000000;
        --text-body: #4A4A4A;
        --font-display: 'Uber Move', 'UberMove', 'Helvetica Neue', Helvetica, Arial, sans-serif;
        --font-body: 'Uber Move Text', 'UberMoveText', 'Helvetica Neue', Helvetica, Arial, sans-serif;
        --font-code: 'JetBrains Mono', monospace;
        --transition-default: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
    }

    /* Styling for visual spec layout */
    .spec-container {
        font-family: var(--font-body);
        color: var(--text-title);
        margin-top: 10px;
    }
    .spec-title-bar {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 30px 0 20px 0;
    }
    .spec-title-indicator {
        background: linear-gradient(135deg, var(--accent-blue), var(--accent-purple));
        width: 6px;
        height: 24px;
        border-radius: 3px;
    }
    .spec-title {
        font-family: var(--font-display) !important;
        font-size: 20px !important;
        font-weight: 700 !important;
        margin: 0 !important;
        color: var(--text-title) !important;
        letter-spacing: -0.02em !important;
    }
    .spec-grid-2 {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 20px;
        margin-bottom: 10px;
    }
    .spec-grid-3 {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 16px;
        margin-bottom: 10px;
    }
    .spec-grid-5 {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 12px;
        margin-bottom: 10px;
    }
    @media (max-width: 768px) {
        .spec-grid-2, .spec-grid-3, .spec-grid-5 {
            grid-template-columns: 1fr !important;
        }
    }
    .spec-card {
        background: rgba(255, 255, 255, 0.8) !important;
        backdrop-filter: blur(24px) !important;
        -webkit-backdrop-filter: blur(24px) !important;
        border: 1px solid var(--hybrid-border) !important;
        border-radius: 16px !important;
        padding: 20px !important;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.05) !important;
        transition: var(--transition-default) !important;
        position: relative;
        overflow: hidden;
    }
    .spec-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, rgba(0, 0, 0, 0.05), rgba(0, 0, 0, 0.01));
        pointer-events: none;
    }
    .spec-card:hover {
        border-color: rgba(0, 0, 0, 0.16) !important;
        transform: translateY(-2px);
    }
    .spec-card p {
        font-size: 15px !important;
        line-height: 1.6 !important;
    }
    .problem-card {
        border-left: 4px solid #ff3b30 !important;
    }
    .solution-card {
        border-left: 4px solid #000000 !important;
    }
    .card-header-red {
        color: #ff3b30;
        font-family: var(--font-display);
        font-weight: 700;
        font-size: 17px;
        margin: 0 0 12px 0;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .card-header-teal {
        color: #000000;
        font-family: var(--font-display);
        font-weight: 700;
        font-size: 17px;
        margin: 0 0 12px 0;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .spec-bullet {
        margin: 8px 0;
        font-size: 15px;
        color: var(--text-body);
        line-height: 1.6;
    }
    .spec-bullet strong {
        color: var(--text-title);
    }
    .step-badge {
        background: var(--accent-blue-container) !important;
        color: #000000 !important;
        font-family: var(--font-code) !important;
        font-weight: 600 !important;
        font-size: 11px !important;
        padding: 3px 8px !important;
        border-radius: 4px !important;
        display: inline-block;
        margin-bottom: 12px !important;
        border: 1px solid rgba(0, 0, 0, 0.1) !important;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }
    .step-title {
        font-family: var(--font-display);
        font-size: 16px;
        font-weight: 700;
        margin: 0 0 8px 0;
        color: var(--text-title);
    }
    .step-desc {
        font-size: 14px;
        color: var(--text-body);
        line-height: 1.6;
        margin: 0;
    }
    .value-metric {
        font-size: 28px;
        font-weight: 800;
        color: #000000;
        margin-bottom: 4px;
        font-family: var(--font-display);
        letter-spacing: -0.02em;
    }
    .value-label {
        font-size: 11px;
        color: var(--text-body);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
        font-family: var(--font-code);
    }

    /* Notice Banner Styling */
    .spec-notice-banner {
        background: rgba(0, 0, 0, 0.02) !important;
        border: 1px solid rgba(0, 0, 0, 0.06) !important;
        border-radius: 12px !important;
        padding: 18px !important;
        margin-bottom: 24px !important;
        font-family: var(--font-body) !important;
    }
    .spec-notice-title {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #000000;
        font-family: var(--font-display);
        font-weight: 700;
        font-size: 15px;
        margin-bottom: 8px;
    }
    .spec-notice-text {
        font-size: 14.5px;
        color: var(--text-body);
        margin: 0 0 10px 0;
        line-height: 1.6;
    }
    .spec-notice-footer {
        font-size: 13px;
        color: var(--text-body);
        border-top: 1px solid rgba(0, 0, 0, 0.06);
        padding-top: 10px;
        font-family: var(--font-body);
    }

    /* Funnel Layout */
    .funnel-container {
        margin-top: 10px;
        display: flex;
        flex-direction: column;
        gap: 12px;
        margin-bottom: 10px;
    }
    .funnel-stage {
        display: flex;
        align-items: center;
        background: rgba(0, 0, 0, 0.01);
        border: 1px solid var(--hybrid-border);
        border-radius: 12px;
        padding: 16px;
        position: relative;
        transition: var(--transition-default);
    }
    .funnel-stage:hover {
        background: rgba(0, 0, 0, 0.02);
        border-color: #000000;
    }
    .funnel-stage-num {
        font-family: var(--font-code);
        font-size: 16px;
        font-weight: 700;
        color: #ffffff;
        width: 36px;
        height: 36px;
        border-radius: 18px;
        background: #000000;
        border: 1px solid #000000;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-right: 20px;
        flex-shrink: 0;
    }
    .funnel-stage-content {
        flex-grow: 1;
    }
    .funnel-stage-title {
        font-family: var(--font-display);
        font-size: 16px;
        font-weight: 700;
        color: var(--text-title);
        margin: 0 0 4px 0;
    }
    .funnel-stage-desc {
        font-size: 14.5px;
        color: var(--text-body);
        line-height: 1.6;
        margin: 0;
    }
    .funnel-stage-math {
        font-family: var(--font-code);
        font-size: 13px;
        color: #333333;
        background: rgba(0, 0, 0, 0.02);
        border: 1px solid rgba(0, 0, 0, 0.05);
        padding: 6px 12px;
        border-radius: 6px;
        margin-top: 8px;
        display: inline-block;
    }
</style>

<!-- BLOCK_HEADER -->
<div class="spec-container">
    <!-- Header -->
    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 24px; border-bottom: 1px solid var(--hybrid-border); padding-bottom: 16px;">
        <div>
            <h1 style="margin: 0; font-family: var(--font-display); font-size: 26px; font-weight: 800; background: linear-gradient(90deg, var(--text-title), var(--text-body)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; letter-spacing: -0.02em;">
                Antigravity Hotel Competitors
            </h1>
            <p style="margin: 4px 0 0 0; font-family: var(--font-body); font-size: 15px; color: var(--text-body);">
                Forward Demand Architecture & Pipeline Logic (Washington D.C. Pilot)
            </p>
        </div>
        <div style="background: var(--accent-blue-container); border: 1px solid rgba(79, 138, 255, 0.2); padding: 4px 10px; border-radius: 6px; font-size: 13px; color: var(--accent-blue); font-family: var(--font-code); font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase;">
            Status: Prototype
        </div>
    </div>

    <!-- Prototype & Data Sources Banner -->
    <div class="spec-notice-banner">
        <div class="spec-notice-title">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
            Proof of Concept Notice & Core Data Sources
        </div>
        <p class="spec-notice-text">
            <strong>Important:</strong> This application is a technical <strong>proof of concept (PoC) prototype</strong>. Operational pricing, availability node charts, and competitor mappings are generated using a blend of simulated records and historical samples, and <strong>should not be treated as live, accurate commercial indicators</strong>.
        </p>
        <div class="spec-notice-footer">
            <strong>Core Data Pipeline Sources:</strong> TripAdvisor (structure & baseline metadata) • Booking.com (pricing nodes trajectory) • Google Places API (ratings, review counts, & hero photos) • Google Maps Distance Matrix API (traffic-aware spatial routing).
        </div>
    </div>

    <!-- Core Business Value Metrics Row -->
    <div class="spec-grid-3">
        <div class="spec-card" style="text-align: center;">
            <div class="value-metric">0%</div>
            <div class="value-label">Operator Bias</div>
            <p style="font-size: 14px; color: var(--text-body); margin: 8px 0 0 0; line-height: 1.5;">
                Programmatic algorithms replace subjective hand-selection of competitor sets.
            </p>
        </div>
        <div class="spec-card" style="text-align: center;">
            <div class="value-metric">8 Node</div>
            <div class="value-label">Temporal Matrix</div>
            <p style="font-size: 14px; color: var(--text-body); margin: 8px 0 0 0; line-height: 1.5;">
                Tracks active prices for 4 quarters (Weekday vs. Weekend).
            </p>
        </div>
        <div class="spec-card" style="text-align: center;">
            <div class="value-metric">&lt; 15 Min</div>
            <div class="value-label">Drive Proximity</div>
            <p style="font-size: 14px; color: var(--text-body); margin: 8px 0 0 0; line-height: 1.5;">
                Uses traffic-aware routing to bypass natural barriers and density blocks.
            </p>
        </div>
    </div>
</div>

<!-- BLOCK_SECTION_1 -->
<div class="spec-container">
    <div class="spec-grid-2">
        <div class="spec-card problem-card">
            <div class="card-header-red">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" style="vertical-align: middle;"><path d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/></svg>
                The Legacy Paradigm (e.g. STR)
            </div>
            <p style="font-size: 15px; color: var(--text-body); line-height: 1.6; margin: 0 0 12px 0;">
                Traditional competitive sets rely on backward-looking metrics and historical index reports, resulting in delayed tactical insights.
            </p>
            <div class="spec-bullet">❌ <strong>Historical Bias:</strong> Evaluates past ADR & Occupancy instead of active booking windows.</div>
            <div class="spec-bullet">❌ <strong>Linear Distance:</strong> Evaluates straight-line paths, ignoring traffic density and natural river/bridge bottlenecks.</div>
            <div class="spec-bullet">❌ <strong>Manual Selection:</strong> Operator bias leads to picking aspirational or weak sets.</div>
        </div>
        <div class="spec-card solution-card">
            <div class="card-header-teal">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" style="vertical-align: middle;"><path d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/></svg>
                The Innovation (Forward Demand)
            </div>
            <p style="font-size: 15px; color: var(--text-body); line-height: 1.6; margin: 0 0 12px 0;">
                Inverts the analytical model to map real-time customer choice and pricing synchronicity at the moment of booking.
            </p>
            <div class="spec-bullet">✓ <strong>Predictive Tracking:</strong> Evaluates price trajectories across future planning windows.</div>
            <div class="spec-bullet">✓ <strong>Traffic-Aware Drivetime:</strong> Respects river crossings, traffic congestion, and physical boundaries.</div>
            <div class="spec-bullet">✓ <strong>Algorithmic Validation:</strong> Restricts sets programmatically to maintain true market parity.</div>
        </div>
    </div>
</div>

<!-- BLOCK_SECTION_2 -->
<div class="spec-container">
    <p style="font-size: 15.5px; color: var(--text-body); line-height: 1.6; margin: 0 0 20px 0;">
        Built on a decoupled model to guarantee zero run-time API latency and support high-frequency frontend rendering.
    </p>
    
    <div class="spec-grid-3">
        <div class="spec-card">
            <div style="font-size: 11px; font-weight: bold; color: var(--accent-blue); margin-bottom: 6px; letter-spacing: 0.05em; text-transform: uppercase; font-family: var(--font-code);">01 • BACKEND</div>
            <h4 style="margin: 0 0 8px 0; font-family: var(--font-display); font-size: 17px; color: var(--text-title);">Offline ETL Engine</h4>
            <p style="font-size: 14px; color: var(--text-body); margin: 0; line-height: 1.6;">
                Python-based script coordinates multi-source scrapers, executes text normalizations, calls Google Places enrichment, and runs spatial matrices.
            </p>
        </div>
        <div class="spec-card">
            <div style="font-size: 11px; font-weight: bold; color: var(--accent-purple); margin-bottom: 6px; letter-spacing: 0.05em; text-transform: uppercase; font-family: var(--font-code);">02 • STORAGE</div>
            <h4 style="margin: 0 0 8px 0; font-family: var(--font-display); font-size: 17px; color: var(--text-title);">Structured Cache</h4>
            <p style="font-size: 14px; color: var(--text-body); margin: 0; line-height: 1.6;">
                Outputs fully compiled relational tables in local storage. Serving static caches removes runtime computational weight entirely.
            </p>
        </div>
        <div class="spec-card">
            <div style="font-size: 11px; font-weight: bold; color: #30d158; margin-bottom: 6px; letter-spacing: 0.05em; text-transform: uppercase; font-family: var(--font-code);">03 • FRONTEND</div>
            <h4 style="margin: 0 0 8px 0; font-family: var(--font-display); font-size: 17px; color: var(--text-title);">Interactive UI Layer</h4>
            <p style="font-size: 14px; color: var(--text-body); margin: 0; line-height: 1.6;">
                Streamlit application instantly loads the structured tables to render map pin alignments, metrics cards, and Plotly pricing charts.
            </p>
        </div>
    </div>
</div>

<!-- BLOCK_SECTION_3 -->
<div class="spec-container">
    <div class="spec-grid-5">
        <div class="spec-card">
            <span class="step-badge">Phase 1</span>
            <h5 class="step-title">Geospatial Grid</h5>
            <p class="step-desc">
                Tiles the target market into interlocking circular search zones to bypass platform limits and extract the complete property baseline.
            </p>
        </div>
        <div class="spec-card">
            <span class="step-badge">Phase 2</span>
            <h5 class="step-title">Pricing Node Matrix</h5>
            <p class="step-desc">
                Queries room rates across 8 active future check-in dates representing corporate (weekday) and leisure (weekend) quarterly seasons.
            </p>
        </div>
        <div class="spec-card">
            <span class="step-badge">Phase 3</span>
            <h5 class="step-title">3-Pass Linkage</h5>
            <p class="step-desc">
                Resolves records across platforms using a physical radius limit (50m), name token normalizations, and Jaro-Winkler string similarity.
            </p>
        </div>
        <div class="spec-card">
            <span class="step-badge">Phase 4</span>
            <h5 class="step-title">Data Purification</h5>
            <p class="step-desc">
                Enriches baseline records with Google Places details and hero photo URLs. Cleans price spikes (Z > 2.5) via adjacent interpolation.
            </p>
        </div>
        <div class="spec-card">
            <span class="step-badge">Phase 5</span>
            <h5 class="step-title">Algorithmic Filter</h5>
            <p class="step-desc">
                Applies Haversine & Google traffic drivetime boundaries to account for congestion and natural barriers, then ranks results via Pearson correlation.
            </p>
        </div>
    </div>
</div>

<!-- BLOCK_SECTION_4 -->
<div class="spec-container">
    <p style="font-size: 15.5px; color: var(--text-body); line-height: 1.6; margin: 0 0 20px 0;">
        To generate the final high-parity competitor set, candidate properties are filtered through a strict, multi-stage exclusionary pipeline. Only properties that satisfy all constraints are passed to the multi-objective optimization ranking engine.
    </p>

    <div class="funnel-container">
        <!-- Stage 1 -->
        <div class="funnel-stage">
            <div class="funnel-stage-num">01</div>
            <div class="funnel-stage-content">
                <h4 class="funnel-stage-title">Haversine Gate (Ellipsoidal Distance Constraint)</h4>
                <p class="funnel-stage-desc">
                    Filters candidates based on raw physical proximity to prune the search space. Properties outside a 6-mile great-circle radius are immediately dropped.
                </p>
                <div class="funnel-stage-math">
                    Target: D<sub>Hav</sub> = 2 · R · arcsin( &radic;<span style="border-top: 1px solid var(--accent-gold); padding-top: 1px;">sin<sup>2</sup>(&Delta;&phi;/2) + cos(&phi;<sub>1</sub>)cos(&phi;<sub>2</sub>)sin<sup>2</sup>(&Delta;&lambda;/2)</span> ) &le; 6.0 mi
                </div>
            </div>
        </div>

        <!-- Stage 2 -->
        <div class="funnel-stage">
            <div class="funnel-stage-num">02</div>
            <div class="funnel-stage-content">
                <h4 class="funnel-stage-title">Drivetime Gate (Anisotropic Routing Constraint)</h4>
                <p class="funnel-stage-desc">
                    Calculates true traffic-aware physical transit cost rather than straight-line distance, bypassing river boundaries, bridges, and gridlock. Candidates with a routing time exceeding 15 minutes are excluded.
                </p>
                <div class="funnel-stage-math">
                    Target: T<sub>Drive</sub>(t) &le; 15.0 min
                </div>
            </div>
        </div>

        <!-- Stage 3 -->
        <div class="funnel-stage">
            <div class="funnel-stage-num">03</div>
            <div class="funnel-stage-content">
                <h4 class="funnel-stage-title">Categorical Gate (Structural & Vibe Alignment)</h4>
                <p class="funnel-stage-desc">
                    Aligns competitor characteristics to match target market segments. Enforces a strict star-rating delta of &plusmn; 1.0 stars and requires a 100% binary match on operational type (extended-stay vs. standard stay).
                </p>
                <div class="funnel-stage-math">
                    Target: |S<sub>comp</sub> - S<sub>subj</sub>| &le; 1.0 &nbsp;&and;&nbsp; C<sub>comp</sub> = C<sub>subj</sub> &isin; {Extended, Standard}
                </div>
            </div>
        </div>

        <!-- Stage 4 -->
        <div class="funnel-stage">
            <div class="funnel-stage-num">04</div>
            <div class="funnel-stage-content">
                <h4 class="funnel-stage-title">Capacity Gate (Operational Volume Parity)</h4>
                <p class="funnel-stage-desc">
                    Filters out scale-incompatible properties (e.g., small Bed & Breakfasts or massive convention hotels). Excludes candidates with a room-count variance greater than 50% relative to the subject.
                </p>
                <div class="funnel-stage-math">
                    Target: &Delta;K = |K<sub>comp</sub> - K<sub>subj</sub>| / K<sub>subj</sub> &le; 0.50
                </div>
            </div>
        </div>

        <!-- Stage 5 -->
        <div class="funnel-stage">
            <div class="funnel-stage-num">05</div>
            <div class="funnel-stage-content">
                <h4 class="funnel-stage-title">Pearson Correlation Gate (Pricing Trajectory Alignment)</h4>
                <p class="funnel-stage-desc">
                    Computes the forward-looking temporal pricing alignment between the candidate and subject property across the 8-node quarterly rate matrix. Properties exhibiting negative pricing correlation (r &lt; 0) are pruned.
                </p>
                <div style="margin-top: 10px; padding: 12px; background: rgba(0,0,0,0.02); border-radius: 8px; border: 1px dashed var(--hybrid-border);">
                    <div style="font-size: 13px; text-transform: uppercase; color: var(--accent-blue); font-family: var(--font-code); margin-bottom: 6px;">Pearson Product-Moment Correlation:</div>
                    <div style="display: flex; align-items: center; justify-content: center; gap: 10px; margin: 16px 0; font-family: var(--font-code); font-size: 15px; color: var(--accent-blue);">
                        <span>r =</span>
                        <div style="display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle;">
                            <span style="border-bottom: 1px solid var(--accent-blue); padding-bottom: 4px; padding-left: 8px; padding-right: 8px;">&Sigma; (X<sub>i</sub> - x̄)(Y<sub>i</sub> - ȳ)</span>
                            <span style="padding-top: 4px;">&radic;<span style="border-top: 1px solid var(--accent-blue); padding-top: 1px; padding-left: 4px; padding-right: 4px;">&Sigma; (X<sub>i</sub> - x̄)<sup>2</sup> &Sigma; (Y<sub>i</sub> - ȳ)<sup>2</sup></span></span>
                        </div>
                    </div>
                    <span style="font-size: 13.5px; color: var(--text-body); display: block; margin-top: 4px;">Where X and Y represent the multi-seasonal pricing nodes of the subject and candidate respectively. Only positive-trajectory properties (r<sub>weekday</sub> &ge; 0 or r<sub>weekend</sub> &ge; 0) qualify.</span>
                </div>
            </div>
        </div>

        <!-- Stage 6 -->
        <div class="funnel-stage">
            <div class="funnel-stage-num">06</div>
            <div class="funnel-stage-content">
                <h4 class="funnel-stage-title">Composite Sorting Engine (Multi-Objective Optimization)</h4>
                <p class="funnel-stage-desc">
                    Ranks all surviving candidates by optimizing for geographic proximity, weekday pricing correlation, and weekend pricing correlation. Weights are adjusted dynamically by the user:
                </p>
                <div style="margin-top: 10px; padding: 12px; background: rgba(0,0,0,0.02); border-radius: 8px; border: 1px dashed var(--hybrid-border);">
                    <div style="font-size: 13px; text-transform: uppercase; color: var(--accent-purple); font-family: var(--font-code); margin-bottom: 6px;">Blended Scoring Function:</div>
                    <div style="display: flex; align-items: center; justify-content: center; gap: 10px; margin: 16px 0; font-family: var(--font-code); font-size: 15px; color: var(--accent-purple);">
                        <span>Score = w<sub>prox</sub> · ( 1 - T<sub>Drive</sub> / 15.0 ) + w<sub>wd</sub> · r<sub>weekday</sub> + w<sub>we</sub> · r<sub>weekend</sub></span>
                    </div>
                    <span style="font-size: 13.5px; color: var(--text-body); display: block; margin-top: 4px;">The top N properties ranked by this score are selected as the final competitive set.</span>
                </div>
            </div>
        </div>
    </div>
</div>
