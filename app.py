import os
import math
import streamlit as st
import folium
from streamlit_folium import st_folium
import plotly.graph_objects as go

import urllib.parse

# Set up page configurations
st.set_page_config(
    page_title="Antigravity Hotel Competitors",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── DYNAMIC CSS STYLE INJECTION (APPLE-GOOGLE OBSIDIAN GLASSMORPHISM) ──
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Syne:wght@500;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');

    :root {
        --hybrid-bg: #0D1117;
        --hybrid-surface: #161B22;
        --hybrid-surface-hover: #1C2128;
        --hybrid-border: #30363D;
        --hybrid-border-hover: #8B949E;
        --accent-blue: #4FC3C3;
        --accent-blue-container: rgba(79, 195, 195, 0.08);
        --accent-blue-hover: #3AADAD;
        --accent-gold: #ff9f0a;
        --accent-purple: #bf5af2;
        --accent-purple-container: rgba(191, 90, 242, 0.1);
        --text-title: #E6EDF3;
        --text-body: #8B949E;
        --font-display: 'Syne', sans-serif;
        --font-body: 'Inter', sans-serif;
        --font-code: 'JetBrains Mono', monospace;
        --transition-default: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
    }

    /* Global Overrides */
    html, body, [data-testid="stAppViewContainer"], .stApp {
        font-family: var(--font-body) !important;
        background-color: var(--hybrid-bg) !important;
        color: var(--text-title) !important;
    }

    /* Ambient Background Glows */
    [data-testid="stAppViewContainer"]::before {
        content: '';
        position: absolute;
        top: -10%;
        left: 20%;
        width: 60vw;
        height: 60vw;
        background: radial-gradient(circle, rgba(79, 195, 195, 0.06) 0%, rgba(0,0,0,0) 70%) !important;
        z-index: -2;
        pointer-events: none;
    }
    [data-testid="stAppViewContainer"]::after {
        content: '';
        position: absolute;
        bottom: 10%;
        right: 10%;
        width: 50vw;
        height: 50vw;
        background: radial-gradient(circle, rgba(191, 90, 242, 0.02) 0%, rgba(0,0,0,0) 70%) !important;
        z-index: -2;
        pointer-events: none;
    }
    
    /* Top Header & Navigation Panel styling */
    [data-testid="stHeader"] {
        background-color: rgba(13, 17, 23, 0.85) !important;
        backdrop-filter: blur(20px) !important;
        -webkit-backdrop-filter: blur(20px) !important;
        border-bottom: 1px solid var(--hybrid-border);
    }
    
    /* Typography */
    h1, h2, h3, h4, h5, h6 {
        font-family: var(--font-display) !important;
        color: var(--text-title) !important;
        letter-spacing: -0.02em !important;
    }
    
    /* Reset default streamlit border wrapper to prevent nested layering */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0px !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
    }
    
    /* Premium Glassmorphic Cards (Matching Main Page Card Style) */
    .glass-card {
        background: rgba(22, 27, 34, 0.7) !important;
        backdrop-filter: blur(24px) !important;
        -webkit-backdrop-filter: blur(24px) !important;
        border: 1px solid var(--hybrid-border) !important;
        border-radius: 16px !important;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5) !important;
        padding: 20px !important;
        transition: var(--transition-default) !important;
        position: relative;
        overflow: hidden;
    }
    .glass-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, rgba(255, 255, 255, 0.12), rgba(255, 255, 255, 0.02));
        pointer-events: none;
    }
    .glass-card:hover {
        border-color: rgba(255, 255, 255, 0.16) !important;
        transform: translateY(-2px);
    }
    
    /* Style folium map container to match glass-card */
    div.element-container:has(iframe[title="streamlit_folium.st_folium"]) {
        background: rgba(22, 27, 34, 0.7) !important;
        backdrop-filter: blur(24px) !important;
        -webkit-backdrop-filter: blur(24px) !important;
        border: 1px solid var(--hybrid-border) !important;
        border-radius: 16px !important;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5) !important;
        padding: 12px !important;
        transition: var(--transition-default) !important;
    }
    div.element-container:has(iframe[title="streamlit_folium.st_folium"]):hover {
        border-color: rgba(255, 255, 255, 0.16) !important;
    }
    div.element-container iframe[title="streamlit_folium.st_folium"] {
        border-radius: 12px !important;
        border: none !important;
        display: block !important;
    }

    
    /* Tab Styling */
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        border: none !important;
        color: var(--text-body) !important;
        font-family: var(--font-display) !important;
        font-size: 16px !important;
        font-weight: 600 !important;
        padding: 10px 24px !important;
        transition: var(--transition-default) !important;
    }
    button[data-baseweb="tab"]:hover {
        color: var(--text-title) !important;
        transform: translateY(-1px);
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--accent-blue) !important;
        border-bottom: 2px solid var(--accent-blue) !important;
    }
    
    /* Selectbox Style */
    div[data-baseweb="select"] > div {
        background-color: var(--hybrid-surface) !important;
        border: 1px solid var(--hybrid-border) !important;
        color: var(--text-title) !important;
        border-radius: 8px !important;
        font-family: var(--font-body) !important;
        font-size: 15px !important;
    }
    
    /* Selectbox focus / active states */
    div[data-baseweb="select"] > div:focus-within {
        border-color: var(--accent-blue) !important;
        box-shadow: 0 0 0 1px var(--accent-blue) !important;
    }
    
    /* Dropdown popup option styling */
    div[data-baseweb="popover"] ul {
        background-color: var(--hybrid-surface) !important;
        border: 1px solid var(--hybrid-border) !important;
    }
    div[data-baseweb="popover"] li {
        color: var(--text-title) !important;
        background-color: transparent !important;
        font-family: var(--font-body) !important;
        font-size: 15px !important;
    }
    div[data-baseweb="popover"] li:hover {
        background-color: var(--hybrid-surface-hover) !important;
        color: var(--accent-blue) !important;
    }
    
    /* Expanders (Competitor Feed) */
    div[data-testid="stExpander"] {
        background: rgba(22, 27, 34, 0.5) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid var(--hybrid-border) !important;
        border-radius: 12px !important;
        margin-bottom: 12px !important;
        transition: var(--transition-default) !important;
    }
    div[data-testid="stExpander"]:hover {
        border-color: rgba(255, 255, 255, 0.16) !important;
        background: rgba(22, 27, 34, 0.7) !important;
    }
    div[data-testid="stExpander"] summary {
        font-family: var(--font-display) !important;
        font-weight: 700 !important;
    }
    div[data-testid="stExpander"] summary > div {
        flex-grow: 1 !important;
        width: 100% !important;
    }
    div[data-testid="stExpander"] summary [data-testid="stMarkdownContainer"] {
        flex-grow: 1 !important;
        width: 100% !important;
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        gap: 16px !important;
    }
    div[data-testid="stExpander"] summary p {
        font-family: var(--font-display) !important;
        font-size: 17px !important;
        font-weight: 700 !important;
        color: var(--text-title) !important;
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        width: 100% !important;
        padding-right: 24px !important;
        gap: 16px !important;
        margin: 0 !important;
    }
    div[data-testid="stExpander"] summary strong,
    div[data-testid="stExpander"] summary [data-testid="stMarkdownContainer"] strong,
    div[data-testid="stExpander"] summary p strong {
        font-size: 27px !important;
        line-height: 1 !important;
        display: inline-block !important;
        vertical-align: middle !important;
        margin-right: 8px !important;
    }
    div[data-testid="stExpander"] summary code,
    div[data-testid="stExpander"] summary [data-testid="stMarkdownContainer"] code,
    div[data-testid="stExpander"] summary p code {
        background-color: rgba(79, 195, 195, 0.12) !important;
        color: #4FC3C3 !important;
        border: 1px solid rgba(79, 195, 195, 0.3) !important;
        border-radius: 8px !important;
        padding: 4px 10px !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 15px !important;
        font-weight: 700 !important;
        letter-spacing: normal !important;
        margin-left: auto !important;
    }
    
    /* Sliders styling */
    .stSlider {
        margin: 0 !important;
        padding: 0 !important;
    }
    .stSlider > div {
        width: 100% !important;
    }
    .stSlider [data-testid="stSliderTickBar"] {
        display: none !important;
    }
    /* Hide default widget labels for weight sliders to prevent any overlap */
    .stSlider div[data-testid="stWidgetLabel"] {
        display: none !important;
    }
    /* Style the slider track */
    .stSlider [data-baseweb="slider"] {
        padding-top: 12px !important;
        margin-bottom: 0px !important;
    }
    /* Style the floating thumb value bubble */
    [data-testid="stThumbValue"], 
    .stSlider [data-testid="stThumbValue"],
    div[role="slider"] > div {
        font-family: var(--font-code) !important;
        font-size: 10px !important;
        font-weight: 700 !important;
        color: var(--accent-blue) !important;
        background-color: transparent !important;
    }
    div[role="slider"] {
        background-color: #E6EDF3 !important;
        border: 1px solid var(--hybrid-border) !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.4) !important;
        width: 14px !important;
        height: 14px !important;
        transition: border-color 0.25s cubic-bezier(0.25, 0.8, 0.25, 1), background-color 0.25s cubic-bezier(0.25, 0.8, 0.25, 1), box-shadow 0.25s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
    }
    div[role="slider"]:hover, div[role="slider"]:active {
        border-color: var(--accent-blue) !important;
        background-color: #FFFFFF !important;
        box-shadow: 0 0 0 3px rgba(79, 195, 195, 0.35), 0 2px 6px rgba(0, 0, 0, 0.4) !important;
    }
    /* BaseWeb slider track selectors override */
    .stSlider [data-baseweb="slider"] > div > div {
        background-color: var(--hybrid-surface-hover) !important;
        background: var(--hybrid-surface-hover) !important;
        height: 4px !important;
    }
    .stSlider [data-baseweb="slider"] > div > div > div {
        background-color: var(--accent-blue) !important;
        background: var(--accent-blue) !important;
    }

    /* Custom Slider Label styling */
    .slider-label-row {
        display: flex !important;
        align-items: center !important;
        gap: 6px !important;
        margin-bottom: 4px !important;
        padding-top: 10px !important;
    }
    .slider-label {
        font-family: var(--font-body) !important;
        font-size: 11px !important;
        font-weight: 500 !important;
        color: var(--text-body) !important;
    }
    .slider-help {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 13px !important;
        height: 13px !important;
        border-radius: 50% !important;
        border: 1px solid var(--hybrid-border) !important;
        color: var(--text-body) !important;
        font-size: 8px !important;
        font-weight: 700 !important;
        cursor: help !important;
        font-family: var(--font-body) !important;
        transition: var(--transition-default) !important;
    }
    .slider-help:hover {
        border-color: var(--hybrid-border-hover) !important;
        color: var(--text-title) !important;
    }

    /* Number Input Custom Styling */
    div[data-testid="stNumberInput"] {
        width: 100% !important;
        margin-top: 0px !important;
    }
    div[data-testid="stNumberInput"] > div {
        width: 100% !important;
    }
    div[data-testid="stNumberInput"] button {
        display: none !important;
    }
    div[data-testid="stNumberInput"] div[data-baseweb="input"] {
        padding-right: 0 !important;
        background-color: var(--hybrid-surface) !important;
        border: 1px solid var(--hybrid-border) !important;
        border-radius: 6px !important;
        height: 30px !important;
        transition: var(--transition-default) !important;
        display: flex !important;
        align-items: center !important;
    }
    div[data-testid="stNumberInput"] div[data-baseweb="input"]:focus-within {
        border-color: var(--accent-blue) !important;
    }
    div[data-testid="stNumberInput"] input {
        font-family: var(--font-code) !important;
        font-size: 10px !important;
        font-weight: 700 !important;
        color: var(--accent-blue) !important;
        text-align: center !important;
        padding: 0 !important;
        height: 28px !important;
    }
    
    /* Buttons and Download button styling */
    div.stButton > button, div.stDownloadButton > button {
        font-family: var(--font-body) !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        padding: 10px 20px !important;
        transition: var(--transition-default) !important;
        border: 1px solid var(--hybrid-border) !important;
        background-color: rgba(255, 255, 255, 0.03) !important;
        color: var(--text-title) !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        border-color: var(--hybrid-border-hover) !important;
        color: var(--accent-blue) !important;
    }

    /* TripAdvisor Competitor Button Style */
    .comp-ta-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background: rgba(255, 255, 255, 0.02) !important;
        color: var(--text-title) !important;
        border: 1px solid var(--hybrid-border) !important;
        border-radius: 6px !important;
        padding: 6px 14px !important;
        text-decoration: none !important;
        font-family: var(--font-body) !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        transition: var(--transition-default) !important;
    }
    .comp-ta-btn:hover {
        background: rgba(255, 255, 255, 0.06) !important;
        border-color: var(--accent-blue) !important;
        color: var(--accent-blue) !important;
        transform: translateY(-1px);
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: var(--hybrid-bg);
    }
    ::-webkit-scrollbar-thumb {
        background: var(--hybrid-border);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: var(--accent-blue);
        border-radius: 4px;
    }

    /* Hiding standard Streamlit header, toolbar, main menu & footer */
    [data-testid="stHeader"],
    [data-testid="stMainMenu"],
    #MainMenu,
    header,
    footer {
        display: none !important;
        visibility: hidden !important;
    }
    [data-testid="stAppViewContainer"] {
        padding-top: 0rem !important;
    }
    [data-testid="stMainBlockContainer"],
    .block-container {
        padding-top: 0.5rem !important;
        padding-bottom: 2rem !important;
    }

    /* Responsive Custom Header styling */
    .custom-header-container {
        padding: 1rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 2rem;
    }
    .custom-header-row {
        display: flex;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
    }
    .custom-back-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        color: var(--text-title);
        text-decoration: none;
        transition: var(--transition-default);
    }
    .custom-back-btn:hover {
        background: rgba(255, 255, 255, 0.08) !important;
        border-color: rgba(255, 255, 255, 0.16) !important;
        color: var(--accent-blue) !important;
        transform: scale(1.05);
    }
    .custom-back-btn svg {
        stroke: var(--accent-blue);
    }
    .custom-header-title {
        font-family: var(--font-display);
        font-size: 26px;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #E6EDF3;
    }
    .custom-header-tag {
        font-family: var(--font-code);
        font-size: 10px;
        color: var(--accent-blue);
        background: var(--accent-blue-container);
        border: 1px solid rgba(79, 195, 195, 0.16);
        padding: 2px 8px;
        border-radius: 4px;
        letter-spacing: 0.05em;
        font-weight: 600;
    }
    .custom-header-subtitle {
        margin-left: auto;
        color: var(--text-body);
        font-size: 13px;
        font-family: var(--font-body);
    }

    /* Competitor Details Responsive Grid */
    .competitor-metrics-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 12px;
        flex-grow: 1;
    }
    @media (max-width: 992px) {
        .competitor-metrics-grid {
            grid-template-columns: repeat(3, 1fr) !important;
        }
    }
    @media (max-width: 768px) {
        .competitor-metrics-grid {
            grid-template-columns: repeat(2, 1fr) !important;
        }
    }
    @media (max-width: 480px) {
        .competitor-metrics-grid {
            grid-template-columns: 1fr !important;
            gap: 8px !important;
        }
    }

    /* Competitor Card Responsive Layout */
    .competitor-info-card {
        display: flex;
        gap: 16px;
        align-items: center;
        border: 1px solid var(--hybrid-border);
        padding: 12px;
        border-radius: 12px;
        background: rgba(22, 27, 34, 0.4);
        width: 100%;
        box-sizing: border-box;
    }
    @media (max-width: 576px) {
        .competitor-info-card {
            flex-direction: column !important;
            align-items: stretch !important;
            gap: 12px !important;
        }
        .competitor-info-card img {
            width: 100% !important;
            height: 140px !important;
        }
    }

    /* Subject Profile responsive grid */
    .subject-profile-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 16px 12px;
        font-family: 'Inter', sans-serif;
        border-top: 1px solid rgba(255,255,255,0.06);
        padding-top: 16px;
        margin-bottom: 16px;
    }
    @media (max-width: 480px) {
        .subject-profile-grid {
            grid-template-columns: 1fr !important;
            gap: 12px !important;
        }
    }

    @media (max-width: 768px) {
        .custom-header-subtitle {
            margin-left: 0 !important;
            width: 100% !important;
            margin-top: 8px !important;
        }
        .custom-header-title {
            font-size: 20px !important;
        }
    }
</style>
""", unsafe_allow_html=True)
# ── CALLBACKS FOR SYNCING SLIDERS AND NUMERIC INPUTS ──────────────────
if "w_prox" not in st.session_state:
    st.session_state.w_prox = 0.40
if "num_prox" not in st.session_state:
    st.session_state.num_prox = 0.40

if "w_wd" not in st.session_state:
    st.session_state.w_wd = 0.30
if "num_wd" not in st.session_state:
    st.session_state.num_wd = 0.30

if "w_we" not in st.session_state:
    st.session_state.w_we = 0.30
if "num_we" not in st.session_state:
    st.session_state.num_we = 0.30

if "max_comps" not in st.session_state:
    st.session_state.max_comps = 10
if "max_comps_slider" not in st.session_state:
    st.session_state.max_comps_slider = 10

def sync_num_to_slider_prox():
    st.session_state.w_prox = st.session_state.num_prox

def sync_slider_to_num_prox():
    st.session_state.num_prox = st.session_state.w_prox

def sync_num_to_slider_wd():
    st.session_state.w_wd = st.session_state.num_wd

def sync_slider_to_num_wd():
    st.session_state.num_wd = st.session_state.w_wd

def sync_num_to_slider_we():
    st.session_state.w_we = st.session_state.num_we

def sync_slider_to_num_we():
    st.session_state.num_we = st.session_state.w_we

def sync_slider_to_num_max_comps():
    st.session_state.max_comps = st.session_state.max_comps_slider

def sync_num_to_slider_max_comps():
    st.session_state.max_comps_slider = st.session_state.max_comps

# ── HELPER FUNCTIONS ─────────────────────────────────────────────────

def get_rank_bubble(rank):
    """Maps a rank number to a premium filled circled number (bubble)."""
    bubbles = {
        1: "❶", 2: "❷", 3: "❸", 4: "❹", 5: "❺",
        6: "❻", 7: "❼", 8: "❽", 9: "❾", 10: "❿",
        11: "⓫", 12: "⓬", 13: "⓭", 14: "⓮", 15: "⓯",
        16: "⓰", 17: "⓱", 18: "⓲", 19: "⓳", 20: "⓴"
    }
    return bubbles.get(rank, f"({rank})")

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculates straight-line miles between two coordinate pairs."""
    R = 3958.8
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c

def pearson_correlation(v1, v2):
    """Computes the Pearson correlation coefficient between two vectors."""
    n = len(v1)
    if n != len(v2) or n == 0:
        return 0.0
    mean1 = sum(v1) / n
    mean2 = sum(v2) / n
    
    num = sum((x - mean1) * (y - mean2) for x, y in zip(v1, v2))
    den1 = sum((x - mean1) ** 2 for x in v1)
    den2 = sum((y - mean2) ** 2 for y in v2)
    
    if den1 == 0 or den2 == 0:
        return 0.0
    return num / math.sqrt(den1 * den2)

def calculate_drivetime_fallback(dist_miles):
    """Deterministic fallback traffic-aware drivetime in minutes based on distance."""
    # Travel speed 25 mph (2.4 mins per mile) + average congestion factor 1.35 + base signal delay 2.0 mins
    drivetime = dist_miles * 2.4 * 1.35 + 2.0
    return round(drivetime, 1)

@st.dialog("Geographic Location Map (Expanded View)", width="large")
def show_large_map(subject_row, top_competitors, stars_html):
    # Initialize folium map centered on subject
    large_m = folium.Map(
        location=[subject_row["latitude"], subject_row["longitude"]],
        zoom_start=13,
        tiles='CartoDB dark_matter',
        control_scale=False
    )
    # Hide default leaflet/OSM attribution control
    large_m.get_root().header.add_child(folium.Element("<style>.leaflet-control-attribution { display: none !important; }</style>"))
    
    # 1. Subject Pulsing Marker
    subj_popup_html = f"""
        <div style="font-family: 'Inter', sans-serif; color: #07080c; font-size: 12px; width: 180px;">
            <b style="font-family: 'Syne', sans-serif; font-size: 13px; font-weight: 700; letter-spacing: -0.01em;">{subject_row['resolved_name']}</b><br/>
            Rating: {stars_html}<br/>
            Capacity: {int(subject_row['capacity'])} Rooms<br/>
            <i>[SUBJECT PROPERTY]</i>
        </div>
    """
    
    pulsing_icon = folium.DivIcon(
        html=f"""
        <div style="position: relative;">
            <div style="
                position: absolute;
                width: 18px;
                height: 18px;
                left: -9px;
                top: -9px;
                background: #4FC3C3;
                border: 2px solid #f5f5f7;
                border-radius: 50%;
                box-shadow: 0 0 12px #4FC3C3;
                animation: pulse 1.6s infinite ease-in-out;
            "></div>
        </div>
        <style>
        @keyframes pulse {{
            0% {{ transform: scale(0.85); opacity: 0.6; box-shadow: 0 0 0 0 rgba(79, 195, 195, 0.7); }}
            70% {{ transform: scale(1.3); opacity: 1; box-shadow: 0 0 0 8px rgba(79, 195, 195, 0); }}
            100% {{ transform: scale(0.85); opacity: 0.6; box-shadow: 0 0 0 0 rgba(79, 195, 195, 0); }}
        }}
        </style>
        """
    )
    
    folium.Marker(
        location=[subject_row["latitude"], subject_row["longitude"]],
        popup=folium.Popup(subj_popup_html, max_width=200),
        icon=pulsing_icon
    ).add_to(large_m)
    
    # 2. Competitor Numbered Pins
    for rank, comp in enumerate(top_competitors, 1):
        comp_popup_html = f"""
            <div style="font-family: 'Inter', sans-serif; color: #07080c; font-size: 12px; width: 200px;">
                <b style="font-family: 'Syne', sans-serif; font-size: 13px; font-weight: 700; letter-spacing: -0.01em;"><span style="font-size: 19px; vertical-align: middle; margin-right: 6px; display: inline-block;">{get_rank_bubble(rank)}</span>{comp['resolved_name']}</b><br/>
                Rating: {'★' * int(comp['star_rating'])}<br/>
                Capacity: {int(comp['capacity'])} Rooms<br/>
                Distance: {comp['distance_miles']} mi ({comp['drivetime_mins']} min)<br/>
                <b>Score: <span style="font-size: 14px; color: #16a085; font-weight: 800;">{comp['composite_score']*100:.1f}</span></b>
            </div>
        """
        
        folium.Marker(
            location=[comp["latitude"], comp["longitude"]],
            popup=folium.Popup(comp_popup_html, max_width=220),
            icon=folium.DivIcon(
                html=f"""
                <div style="
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    width: 28px;
                    height: 28px;
                    left: -14px;
                    top: -14px;
                    background: #ff9f0a;
                    border: 2px solid #f5f5f7;
                    border-radius: 50%;
                    color: #07080c;
                    font-weight: 700;
                    font-size: 13px;
                    font-family: 'JetBrains Mono', monospace;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.5);
                    position: absolute;
                ">{rank}</div>
                """
            )
        ).add_to(large_m)
        
    st_folium(large_m, use_container_width=True, height=600, returned_objects=[])

@st.dialog("Washington D.C. Hotel Market Map (Expanded View)", width="large")
def show_large_general_map(props_df):
    large_m_general = folium.Map(
        location=[38.9072, -77.0369],
        zoom_start=12,
        tiles='CartoDB dark_matter',
        control_scale=False
    )
    # Hide default leaflet/OSM attribution control
    large_m_general.get_root().header.add_child(folium.Element("<style>.leaflet-control-attribution { display: none !important; }</style>"))
    
    for _, row in props_df.iterrows():
        popup_html = f"""
            <div style="font-family: 'Inter', sans-serif; color: #07080c; font-size: 12px; width: 180px;">
                <b style="font-family: 'Syne', sans-serif; font-size: 12px; font-weight: 700; letter-spacing: -0.01em;">{row['resolved_name']}</b><br/>
                Rating: {'★' * int(row['star_rating'])}<br/>
                Capacity: {int(row['capacity'])} Rooms<br/>
                Price Tier: {row['price_tier']}<br/>
                Stay: {'Extended' if row['is_extended_stay'] else 'Standard'}
            </div>
        """
        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=5,
            popup=folium.Popup(popup_html, max_width=200),
            color="#4FC3C3",
            fill=True,
            fill_color="#07080c",
            fill_opacity=0.8,
            weight=1.5
        ).add_to(large_m_general)
        
    st_folium(large_m_general, use_container_width=True, height=600, returned_objects=[])

class SimpleDataFrame:
    def __init__(self, data):
        self.data = data
        
    def __len__(self):
        return len(self.data)
        
    def iterrows(self):
        for idx, row in enumerate(self.data):
            yield idx, row
            
    def __getitem__(self, key):
        if isinstance(key, str):
            class Series:
                def __init__(self, values):
                    self.values = values
                def tolist(self):
                    return self.values
                def __eq__(self, other):
                    return [v == other for v in self.values]
                def __getitem__(self, idx):
                    return self.values[idx]
            return Series([row[key] for row in self.data])
            
        elif isinstance(key, list):
            filtered_data = [row for row, keep in zip(self.data, key) if keep]
            return SimpleDataFrame(filtered_data)
            
    @property
    def iloc(self):
        class ILoc:
            def __init__(self, df):
                self.df = df
            def __getitem__(self, idx):
                return self.df.data[idx]
        return ILoc(self)

@st.cache_data
def load_data():
    master_file = "properties_master.csv"
    comps_file = "precomputed_comps.csv"
    
    if not os.path.exists(master_file) or not os.path.exists(comps_file):
        st.error("ETL CSV output files not found! Please run the pipeline script first.")
        return None, None
        
    import csv
    
    def parse_val(val):
        if val == "" or val is None:
            return None
        if val == "True":
            return True
        if val == "False":
            return False
        try:
            if "." in val:
                return float(val)
            else:
                return int(val)
        except ValueError:
            return val
            
    props_list = []
    with open(master_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            parsed_row = {k: parse_val(v) for k, v in row.items()}
            props_list.append(parsed_row)
            
    comps_list = []
    with open(comps_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            parsed_row = {k: parse_val(v) for k, v in row.items()}
            comps_list.append(parsed_row)
            
    return SimpleDataFrame(props_list), SimpleDataFrame(comps_list)

props_df, comps_df = load_data()

google_maps_api_key = os.getenv("GOOGLE_MAPS_API_KEY", "")

def append_api_key(url, key):
    if not url or "maps.googleapis.com" not in url or not key:
        return url
    return f"{url}&key={key}"

if props_df is not None and comps_df is not None:
    
    # Build a lookup dict from precomputed comps for traffic-aware Google drivetimes
    drivetime_lookup = {}
    for _, row in comps_df.iterrows():
        drivetime_lookup[(row['subject_id'], row['competitor_id'])] = row['drivetime_mins']

    # ── HEADER RENDER ────────────────────────────────────────────────
    st.markdown("""
        <div class="custom-header-container">
            <div class="custom-header-row">
                <span class="custom-header-title">
                    ANTIGRAVITY <span style="color: #4FC3C3; font-weight: 400;">HOTEL COMPETITORS</span>
                </span>
                <span class="custom-header-tag">
                    DC HOTELS PILOT
                </span>
                <span class="custom-header-subtitle">
                    <b>Forward Demand</b> &bull; Consumer Choice & Price Elasticity
                </span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["Competitor Set Analyzer", "Engineering Blueprint & Specs"])

    with tab1:
        # Layout splitting: Column A (40% width) and Column B (60% width)
        col_a, col_b = st.columns([2, 3], gap="large")

        with col_a:
            # ── SUBJECT PROPERTY SELECTOR ──
            st.markdown("### Select Subject Hotel")
            hotel_names = props_df["resolved_name"].tolist()
            try:
                default_idx = hotel_names.index("The Watergate Hotel")
            except ValueError:
                default_idx = 0
                
            selected_name = st.selectbox(
                label="Search & Select Subject Hotel",
                options=hotel_names,
                index=default_idx,
                placeholder="Search & select a subject hotel...",
                label_visibility="collapsed"
            )
            
            # ── INTERACTIVE WEIGHT CONTROL SLIDERS ──
            st.markdown("### Scoring Model Weights")
            
            # Proximity Block
            st.markdown("""
                <div class="slider-label-row">
                    <span class="slider-label">Proximity Weight</span>
                    <span class="slider-help" title="Weight given to geographical drivetime proximity.">?</span>
                </div>
            """, unsafe_allow_html=True)
            w_col_1, n_col_1 = st.columns([3, 1])
            with w_col_1:
                w_prox = st.slider(
                    "Proximity Slider", 0.0, 1.0, 
                    key="w_prox", on_change=sync_slider_to_num_prox, 
                    label_visibility="collapsed"
                )
            with n_col_1:
                st.number_input(
                    "Proximity Value Input", 0.0, 1.0, step=0.05, 
                    key="num_prox", on_change=sync_num_to_slider_prox, 
                    label_visibility="collapsed"
                )

            # Weekday Block
            st.markdown("""
                <div class="slider-label-row">
                    <span class="slider-label">Weekday Price Correlation Weight</span>
                    <span class="slider-help" title="Weight given to corporate weekday pricing synchronicity.">?</span>
                </div>
            """, unsafe_allow_html=True)
            w_col_2, n_col_2 = st.columns([3, 1])
            with w_col_2:
                w_wd = st.slider(
                    "Weekday Slider", 0.0, 1.0, 
                    key="w_wd", on_change=sync_slider_to_num_wd, 
                    label_visibility="collapsed"
                )
            with n_col_2:
                st.number_input(
                    "Weekday Value Input", 0.0, 1.0, step=0.05, 
                    key="num_wd", on_change=sync_num_to_slider_wd, 
                    label_visibility="collapsed"
                )

            # Weekend Block
            st.markdown("""
                <div class="slider-label-row">
                    <span class="slider-label">Weekend Price Correlation Weight</span>
                    <span class="slider-help" title="Weight given to leisure weekend pricing synchronicity.">?</span>
                </div>
            """, unsafe_allow_html=True)
            w_col_3, n_col_3 = st.columns([3, 1])
            with w_col_3:
                w_we = st.slider(
                    "Weekend Slider", 0.0, 1.0, 
                    key="w_we", on_change=sync_slider_to_num_we, 
                    label_visibility="collapsed"
                )
            with n_col_3:
                st.number_input(
                    "Weekend Value Input", 0.0, 1.0, step=0.05, 
                    key="num_we", on_change=sync_num_to_slider_we, 
                    label_visibility="collapsed"
                )

            # Max Competitors Block
            st.markdown("""
                <div class="slider-label-row">
                    <span class="slider-label">Max Competitors to Display</span>
                    <span class="slider-help" title="Limit the number of top-matching competitive properties to render in the feed.">?</span>
                </div>
            """, unsafe_allow_html=True)
            col_max_s, col_max_n = st.columns([3, 1])
            with col_max_s:
                max_comps_slider = st.slider(
                    "Max Comps Slider", 1, 20, 
                    key="max_comps_slider", on_change=sync_slider_to_num_max_comps, 
                    label_visibility="collapsed"
                )
            with col_max_n:
                max_comps = st.number_input(
                    "Max Comps Input", 1, 20, step=1, 
                    key="max_comps", on_change=sync_num_to_slider_max_comps, 
                    label_visibility="collapsed"
                )
                
            # Normalize weights dynamically in memory
            total_w = w_prox + w_wd + w_we
            if total_w > 0:
                n_prox = w_prox / total_w
                n_wd = w_wd / total_w
                n_we = w_we / total_w
            else:
                n_prox, n_wd, n_we = 0.40, 0.30, 0.30  # Fallback to default
                
            # Visual indicator of current normalized weights
            st.markdown(f"""
                <div style="margin-bottom: 20px; font-family: 'Inter'; font-size: 12px; color: #86868b; display: flex; justify-content: space-between;">
                    <span>Proximity: <b>{n_prox:.0%}</b></span>
                    <span>Weekday Sync: <b>{n_wd:.0%}</b></span>
                    <span>Weekend Sync: <b>{n_we:.0%}</b></span>
                </div>
            """, unsafe_allow_html=True)
            
            # Keep tracks of computed competitors in state or outer scope
            top_competitors = []
            
            if selected_name is not None:
                subject_row = props_df[props_df["resolved_name"] == selected_name].iloc[0]
                subj_id = subject_row["property_id"]
                
                # ── SUBJECT PROFILE CARD ──
                st.markdown("### Subject Profile")
                
                stars_html = "★" * int(subject_row["star_rating"])
                if subject_row["star_rating"] % 1 != 0:
                    stars_html += "½"
                    
                is_ext_str = "Extended Stay" if subject_row["is_extended_stay"] else "Standard Stay"
                ext_badge_color = "#bf5af2" if subject_row["is_extended_stay"] else "#4FC3C3"
                
                subject_image_url = append_api_key(subject_row['hero_image_url'], google_maps_api_key)
                st.markdown(f"""
                    <div class="glass-card" style="margin-bottom: 24px;">
                        <div style="position: relative; overflow: hidden; border-radius: 10px; margin-bottom: 16px;">
                            <img src="{subject_image_url}" style="width: 100%; height: 160px; object-fit: cover; transition: transform 0.5s ease;" />
                        </div>
                        <span style="font-family: 'JetBrains Mono', monospace; font-size: 10px; color: {ext_badge_color}; background: {ext_badge_color}1a; border: 1px solid {ext_badge_color}33; padding: 2px 6px; border-radius: 4px; font-weight: 600; letter-spacing: 0.05em;">
                            {is_ext_str.upper()}
                        </span>
                        <h3 style="font-family: 'Syne', sans-serif; font-weight: 700; margin: 10px 0 4px 0; color: #E6EDF3; font-size: 20px; letter-spacing: -0.02em;">{subject_row['resolved_name']}</h3>
                        <div style="display: flex; align-items: center; gap: 6px; margin-bottom: 16px;">
                            <span style="color: #ff9f0a; font-size: 14px;">{stars_html}</span>
                            <span style="color: #8B949E; font-size: 12px; font-family: 'Inter', sans-serif;">{subject_row['review_score']} / 5.0 ({int(subject_row['review_count']):,} reviews)</span>
                        </div>
                        <div class="subject-profile-grid">
                            <div>
                                <div style="font-size: 9px; color: #8B949E; font-family: 'JetBrains Mono', monospace; letter-spacing: 0.05em;">CAPACITY</div>
                                <div style="font-size: 14px; color: #E6EDF3; font-weight: 600; margin-top: 2px; font-family: 'JetBrains Mono', monospace;">{int(subject_row['capacity'])} Rooms</div>
                            </div>
                            <div>
                                <div style="font-size: 9px; color: #8B949E; font-family: 'JetBrains Mono', monospace; letter-spacing: 0.05em;">PRICE TIER</div>
                                <div style="font-size: 14px; color: #E6EDF3; font-weight: 600; margin-top: 2px;">{subject_row['price_tier']}</div>
                            </div>
                            <div>
                                <div style="font-size: 9px; color: #8B949E; font-family: 'JetBrains Mono', monospace; letter-spacing: 0.05em;">LATITUDE</div>
                                <div style="font-size: 14px; color: #E6EDF3; font-weight: 600; margin-top: 2px; font-family: 'JetBrains Mono', monospace;">{subject_row['latitude']:.4f}°</div>
                            </div>
                            <div>
                                <div style="font-size: 9px; color: #8B949E; font-family: 'JetBrains Mono', monospace; letter-spacing: 0.05em;">LONGITUDE</div>
                                <div style="font-size: 14px; color: #E6EDF3; font-weight: 600; margin-top: 2px; font-family: 'JetBrains Mono', monospace;">{subject_row['longitude']:.4f}°</div>
                            </div>
                        </div>
                        <div>
                            <a href="https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(subject_row['resolved_name'] + ' Washington D.C.')}" target="_blank" style="
                                display: inline-flex;
                                align-items: center;
                                justify-content: center;
                                width: 100%;
                                background: rgba(255, 255, 255, 0.03);
                                color: #E6EDF3;
                                border: 1px solid var(--hybrid-border);
                                border-radius: 8px;
                                padding: 10px 0;
                                text-decoration: none;
                                font-family: 'Inter', sans-serif;
                                font-weight: 600;
                                font-size: 13px;
                                transition: var(--transition-default);
                            " onmouseover="this.style.borderColor='var(--accent-blue)'; this.style.color='var(--accent-blue)'; this.style.background='rgba(255,255,255,0.06)';" onmouseout="this.style.borderColor='var(--hybrid-border)'; this.style.color='#E6EDF3'; this.style.background='rgba(255, 255, 255, 0.03)';">
                                Search on Google Maps <span style="margin-left: 4px; font-size: 9px;">↗</span>
                            </a>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
                # ── CALCULATE COMPETITORS DYNAMICALLY ──
                candidates = []
                sub_wd_vec = [subject_row[f"price_wd_q{i}"] for i in range(1, 5)]
                sub_we_vec = [subject_row[f"price_we_q{i}"] for i in range(1, 5)]
                
                for _, candidate in props_df.iterrows():
                    cand_id = candidate["property_id"]
                    if cand_id == subj_id:
                        continue
                        
                    # Gate 1: Haversine distance <= 6.0 miles
                    dist_miles = haversine_distance(
                        subject_row["latitude"], subject_row["longitude"],
                        candidate["latitude"], candidate["longitude"]
                    )
                    if dist_miles > 6.0:
                        continue
                        
                    # Gate 2: Star rating parity within +/- 1.0 stars
                    star_diff = abs(subject_row["star_rating"] - candidate["star_rating"])
                    if star_diff > 1.0:
                        continue
                        
                    # Gate 3: Extended stay matches
                    if subject_row["is_extended_stay"] != candidate["is_extended_stay"]:
                        continue
                        
                    # Gate 4: Capacity within +/- 50%
                    cap_diff_ratio = abs(subject_row["capacity"] - candidate["capacity"]) / subject_row["capacity"]
                    if cap_diff_ratio > 0.50:
                        continue
                        
                    # Gate 5: Pearson correlation r >= 0
                    cand_wd_vec = [candidate[f"price_wd_q{i}"] for i in range(1, 5)]
                    r_wd = pearson_correlation(sub_wd_vec, cand_wd_vec)
                    
                    cand_we_vec = [candidate[f"price_we_q{i}"] for i in range(1, 5)]
                    r_we = pearson_correlation(sub_we_vec, cand_we_vec)
                    
                    if r_wd < 0.0 or r_we < 0.0:
                        continue
                        
                    # Gate 6: Drivetime <= 15 mins (lookup precomputed or calculate fallback)
                    drivetime = drivetime_lookup.get((subj_id, cand_id))
                    if drivetime is None:
                        drivetime = calculate_drivetime_fallback(dist_miles)
                        
                    if drivetime > 15.0:
                        continue
                        
                    # Gate 7: Blended score
                    proximity_score = max(0.0, 1.0 - (drivetime / 15.0))
                    composite_score = (n_prox * proximity_score) + (n_wd * r_wd) + (n_we * r_we)
                    
                    candidates.append({
                        "property_id": cand_id,
                        "resolved_name": candidate["resolved_name"],
                        "latitude": candidate["latitude"],
                        "longitude": candidate["longitude"],
                        "star_rating": candidate["star_rating"],
                        "review_score": candidate["review_score"],
                        "review_count": candidate["review_count"],
                        "capacity": candidate["capacity"],
                        "price_tier": candidate["price_tier"],
                        "hero_image_url": candidate["hero_image_url"],
                        "is_extended_stay": candidate["is_extended_stay"],
                        "ta_url": candidate["ta_url"],
                        "distance_miles": round(dist_miles, 2),
                        "drivetime_mins": drivetime,
                        "r_wd": r_wd,
                        "r_we": r_we,
                        "composite_score": round(composite_score, 4),
                        
                        # Weekday and Weekend price arrays for plotting
                        "prices_wd": cand_wd_vec,
                        "prices_we": cand_we_vec
                    })
                    
                # Sort descending by composite score and take top max_comps
                candidates.sort(key=lambda x: x["composite_score"], reverse=True)
                top_competitors = candidates[:int(max_comps)]
                
                # ── FOLIUM MINI-MAP DISPLAY ──
                # Header row with title and a compact fullscreen button
                m_title_col, m_btn_col = st.columns([10, 1])
                with m_title_col:
                    st.markdown("### Location Map")
                with m_btn_col:
                    if st.button("⛶", key="expand_map_btn", use_container_width=True):
                        show_large_map(subject_row, top_competitors, stars_html)
                
                # Initialize folium map centered on subject
                m = folium.Map(
                    location=[subject_row["latitude"], subject_row["longitude"]],
                    zoom_start=13,
                    tiles='CartoDB dark_matter',
                    control_scale=False
                )
                # Hide default leaflet/OSM attribution control
                m.get_root().header.add_child(folium.Element("<style>.leaflet-control-attribution { display: none !important; }</style>"))
                
                # 1. Subject Pulsing Marker
                subj_popup_html = f"""
                    <div style="font-family: 'Inter', sans-serif; color: #07080c; font-size: 12px; width: 180px;">
                        <b style="font-family: 'Syne', sans-serif; font-size: 13px; font-weight: 700; letter-spacing: -0.01em;">{subject_row['resolved_name']}</b><br/>
                        Rating: {stars_html}<br/>
                        Capacity: {int(subject_row['capacity'])} Rooms<br/>
                        <i>[SUBJECT PROPERTY]</i>
                    </div>
                """
                
                pulsing_icon = folium.DivIcon(
                    html=f"""
                    <div style="position: relative;">
                        <div style="
                            position: absolute;
                            width: 18px;
                            height: 18px;
                            left: -9px;
                            top: -9px;
                            background: #4FC3C3;
                            border: 2px solid #f5f5f7;
                            border-radius: 50%;
                            box-shadow: 0 0 12px #4FC3C3;
                            animation: pulse 1.6s infinite ease-in-out;
                        "></div>
                    </div>
                    <style>
                    @keyframes pulse {{
                        0% {{ transform: scale(0.85); opacity: 0.6; box-shadow: 0 0 0 0 rgba(79, 195, 195, 0.7); }}
                        70% {{ transform: scale(1.3); opacity: 1; box-shadow: 0 0 0 8px rgba(79, 195, 195, 0); }}
                        100% {{ transform: scale(0.85); opacity: 0.6; box-shadow: 0 0 0 0 rgba(79, 195, 195, 0); }}
                    }}
                    </style>
                    """
                )
                
                folium.Marker(
                    location=[subject_row["latitude"], subject_row["longitude"]],
                    popup=folium.Popup(subj_popup_html, max_width=200),
                    icon=pulsing_icon
                ).add_to(m)
                
                # 2. Competitor Numbered Pins
                for rank, comp in enumerate(top_competitors, 1):
                    comp_popup_html = f"""
                        <div style="font-family: 'Inter', sans-serif; color: #07080c; font-size: 12px; width: 200px;">
                            <b style="font-family: 'Syne', sans-serif; font-size: 13px; font-weight: 700; letter-spacing: -0.01em;"><span style="font-size: 19px; vertical-align: middle; margin-right: 6px; display: inline-block;">{get_rank_bubble(rank)}</span>{comp['resolved_name']}</b><br/>
                            Rating: {'★' * int(comp['star_rating'])}<br/>
                            Capacity: {int(comp['capacity'])} Rooms<br/>
                            Distance: {comp['distance_miles']} mi ({comp['drivetime_mins']} min)<br/>
                            <b>Score: <span style="font-size: 14px; color: #16a085; font-weight: 800;">{comp['composite_score']*100:.1f}</span></b>
                        </div>
                    """
                    
                    folium.Marker(
                        location=[comp["latitude"], comp["longitude"]],
                        popup=folium.Popup(comp_popup_html, max_width=220),
                        icon=folium.DivIcon(
                            html=f"""
                            <div style="
                                display: flex;
                                align-items: center;
                                justify-content: center;
                                width: 28px;
                                height: 28px;
                                left: -14px;
                                top: -14px;
                                background: #ff9f0a;
                                border: 2px solid #f5f5f7;
                                border-radius: 50%;
                                color: #07080c;
                                font-weight: 700;
                                font-size: 13px;
                                font-family: 'JetBrains Mono', monospace;
                                box-shadow: 0 2px 8px rgba(0,0,0,0.5);
                                position: absolute;
                            ">{rank}</div>
                            """
                        )
                    ).add_to(m)
                    
                st_folium(m, use_container_width=True, height=350, returned_objects=[])
                
            else:
                # ── FOLIUM GENERAL MARKET MAP DISPLAY ──
                m_gen_title_col, m_gen_btn_col = st.columns([10, 1])
                with m_gen_title_col:
                    st.markdown("### Washington D.C. Hotel Market Map")
                with m_gen_btn_col:
                    if st.button("⛶", key="expand_gen_map_btn", use_container_width=True):
                        show_large_general_map(props_df)
                m_general = folium.Map(
                    location=[38.9072, -77.0369],
                    zoom_start=12,
                    tiles='CartoDB dark_matter',
                    control_scale=False
                )
                # Hide default leaflet/OSM attribution control
                m_general.get_root().header.add_child(folium.Element("<style>.leaflet-control-attribution { display: none !important; }</style>"))
                
                for _, row in props_df.iterrows():
                    popup_html = f"""
                        <div style="font-family: 'Inter', sans-serif; color: #07080c; font-size: 12px; width: 180px;">
                            <b style="font-family: 'Syne', sans-serif; font-size: 12px; font-weight: 700; letter-spacing: -0.01em;">{row['resolved_name']}</b><br/>
                            Rating: {'★' * int(row['star_rating'])}<br/>
                            Capacity: {int(row['capacity'])} Rooms<br/>
                            Price Tier: {row['price_tier']}<br/>
                            Stay: {'Extended' if row['is_extended_stay'] else 'Standard'}
                        </div>
                    """
                    folium.CircleMarker(
                        location=[row["latitude"], row["longitude"]],
                        radius=5,
                        popup=folium.Popup(popup_html, max_width=200),
                        color="#4FC3C3",
                        fill=True,
                        fill_color="#07080c",
                        fill_opacity=0.8,
                        weight=1.5
                    ).add_to(m_general)
                    
                st_folium(m_general, use_container_width=True, height=350, returned_objects=[])

        with col_b:
            if selected_name is not None:
                # ── COLUMN B: SCROLLABLE COMPETITOR FEED & CHARTS ──
                st.markdown(f"### Competitive Set Feed ({len(top_competitors)} Properties Discovered)")
                
                if not top_competitors:
                    st.info("No competitors found matching the current gating criteria and weight combinations.")
                else:
                    # Helper to build Plotly figures
                    def create_trajectory_chart(title, x_labels, y_subj, y_comp, name_subj, name_comp):
                        fig = go.Figure()
                        # Subject line
                        fig.add_trace(go.Scatter(
                            x=x_labels,
                            y=y_subj,
                            name="Subject",
                            line=dict(color='#4FC3C3', width=2, shape='spline'),
                            marker=dict(size=6, color='#4FC3C3', line=dict(color='#0D1117', width=1.5)),
                            mode='lines+markers'
                        ))
                        # Competitor line
                        fig.add_trace(go.Scatter(
                            x=x_labels,
                            y=y_comp,
                            name="Competitor",
                            line=dict(color='#ff9f0a', width=2, shape='spline', dash='dash'),
                            marker=dict(size=6, color='#ff9f0a', line=dict(color='#0D1117', width=1.5)),
                            mode='lines+markers'
                        ))
                        
                        fig.update_layout(
                            title=dict(
                                text=title,
                                font=dict(family='Syne', size=13, color='#E6EDF3')
                            ),
                            height=220,
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            margin=dict(l=40, r=15, t=40, b=25),
                            legend=dict(
                                orientation="h",
                                yanchor="bottom",
                                y=1.02,
                                xanchor="right",
                                x=1,
                                font=dict(family='Inter', size=9, color='#8B949E')
                            ),
                            xaxis=dict(
                                showgrid=True,
                                gridcolor='rgba(48, 54, 61, 0.3)',
                                tickfont=dict(family='JetBrains Mono', size=10, color='#8B949E')
                            ),
                            yaxis=dict(
                                showgrid=True,
                                gridcolor='rgba(48, 54, 61, 0.3)',
                                tickprefix='$',
                                tickfont=dict(family='JetBrains Mono', size=10, color='#8B949E')
                            ),
                            hovermode="x unified",
                            hoverlabel=dict(
                                bgcolor='rgba(13, 17, 23, 0.95)',
                                bordercolor='rgba(48, 54, 61, 0.8)',
                                font_family='JetBrains Mono',
                                font_size=10,
                                font_color='#E6EDF3'
                            )
                        )
                        return fig

                    quarters = ["Q1", "Q2", "Q3", "Q4"]
                    
                    # ── CONSOLIDATED TRAJECTORY CHART SELECTBOX & PANEL ──
                    comp_options = [f"{get_rank_bubble(rank)} {c['resolved_name']} (Score: {c['composite_score']*100:.1f})" for rank, c in enumerate(top_competitors, 1)]
                    
                    st.markdown("""
                        <div style="margin-top: 10px; margin-bottom: 8px;">
                            <label style="font-family: 'Inter', sans-serif; font-size: 12px; color: var(--text-body); font-weight: 500;">
                                Select Competitor for Price Trajectory Comparison
                            </label>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    selected_comp_option = st.selectbox(
                        "Select Competitor for Detailed Chart Comparison",
                        options=comp_options,
                        index=0,
                        label_visibility="collapsed",
                        key="selected_chart_comp_dropdown"
                    )
                    selected_idx = comp_options.index(selected_comp_option)
                    selected_comp = top_competitors[selected_idx]
                    
                    # Side-by-side charts for the selected competitor
                    chart_col1, chart_col2 = st.columns(2)
                    with chart_col1:
                        fig_wd = create_trajectory_chart(
                            title=f"Weekday Corporate: Subject vs {get_rank_bubble(selected_idx+1)}",
                            x_labels=quarters,
                            y_subj=sub_wd_vec,
                            y_comp=selected_comp["prices_wd"],
                            name_subj=selected_name,
                            name_comp=selected_comp["resolved_name"]
                        )
                        st.plotly_chart(fig_wd, use_container_width=True, key="wd_chart_main")
                        
                    with chart_col2:
                        fig_we = create_trajectory_chart(
                            title=f"Weekend Leisure: Subject vs {get_rank_bubble(selected_idx+1)}",
                            x_labels=quarters,
                            y_subj=sub_we_vec,
                            y_comp=selected_comp["prices_we"],
                            name_subj=selected_name,
                            name_comp=selected_comp["resolved_name"]
                        )
                        st.plotly_chart(fig_we, use_container_width=True, key="we_chart_main")
                    
                    st.markdown("""<hr style="border: 0; border-top: 1px solid var(--hybrid-border); margin: 24px 0 16px 0;" />""", unsafe_allow_html=True)
                    st.markdown("### Discovered Competitors List")
                    
                    # Render scrollable feed (WITHOUT Plotly charts inside expanders)
                    for rank, comp in enumerate(top_competitors, 1):
                        # Expander Header text containing Rank Bubble, Name, and Rounded Rectangle Score on 100 Scale
                        header_label = f"**{get_rank_bubble(rank)}** &nbsp; {comp['resolved_name']} `{comp['composite_score']*100:.1f}`"
                        
                        with st.expander(header_label, expanded=(rank == 1)):
                            comp_image_url = append_api_key(comp['hero_image_url'], google_maps_api_key)
                            # Quick info bar inside expander with thumbnail image and structured 5-column grid
                            st.markdown(f"""
                                <div class="competitor-info-card">
                                    <img src="{comp_image_url}" style="width: 110px; height: 75px; object-fit: cover; border-radius: 8px; border: 1px solid var(--hybrid-border);" />
                                    <div class="competitor-metrics-grid">
                                        <div>
                                            <div style="font-size: 8px; color: var(--text-body); font-family: 'JetBrains Mono', monospace; letter-spacing: 0.05em; text-transform: uppercase;">DRIVETIME (DRIVE DISTANCE)</div>
                                            <div style="font-size: 12px; color: var(--text-title); font-weight: 600; font-family: 'JetBrains Mono', monospace; margin-top: 2px;">{comp['drivetime_mins']} min ({comp['distance_miles']} mi)</div>
                                        </div>
                                        <div>
                                            <div style="font-size: 8px; color: var(--text-body); font-family: 'JetBrains Mono', monospace; letter-spacing: 0.05em; text-transform: uppercase;">STAR RATING</div>
                                            <div style="font-size: 12px; color: var(--accent-gold); font-weight: 600; font-family: 'JetBrains Mono', monospace; margin-top: 2px;">{comp['star_rating']}★</div>
                                        </div>
                                        <div>
                                            <div style="font-size: 8px; color: var(--text-body); font-family: 'JetBrains Mono', monospace; letter-spacing: 0.05em; text-transform: uppercase;">ROOM CAPACITY</div>
                                            <div style="font-size: 12px; color: var(--text-title); font-weight: 600; font-family: 'JetBrains Mono', monospace; margin-top: 2px;">{int(comp['capacity'])}</div>
                                        </div>
                                        <div>
                                            <div style="font-size: 8px; color: var(--text-body); font-family: 'JetBrains Mono', monospace; letter-spacing: 0.05em; text-transform: uppercase;">WEEKDAY CORRELATION</div>
                                            <div style="font-size: 12px; color: #30d158; font-weight: 600; font-family: 'JetBrains Mono', monospace; margin-top: 2px;">{comp['r_wd']:.3f}</div>
                                        </div>
                                        <div>
                                            <div style="font-size: 8px; color: var(--text-body); font-family: 'JetBrains Mono', monospace; letter-spacing: 0.05em; text-transform: uppercase;">WEEKEND CORRELATION</div>
                                            <div style="font-size: 12px; color: #30d158; font-weight: 600; font-family: 'JetBrains Mono', monospace; margin-top: 2px;">{comp['r_we']:.3f}</div>
                                        </div>
                                    </div>
                                </div>
                            """, unsafe_allow_html=True)
                            
                            # Subtly placed Google Maps button
                            st.markdown(f"""
                                <div style="text-align: right; margin-top: 8px;">
                                    <a href="https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(comp['resolved_name'] + ' Washington D.C.')}" target="_blank" class="comp-ta-btn">
                                        Search Competitor on Google Maps <span style="margin-left: 4px; font-size: 8px;">↗</span>
                                    </a>
                                </div>
                            """, unsafe_allow_html=True)
            else:
                # ── COLUMN B: INITIAL STATE (NO SELECTION) ──
                st.markdown("### Competitive Set Feed")
                st.markdown(f"""
                    <div class="glass-card" style="
                        text-align: center;
                        margin-top: 24px;
                    ">
                        <div style="display: flex; justify-content: center; gap: 8px; margin-bottom: 24px;">
                            <div style="width: 8px; height: 8px; border-radius: 50%; background-color: #4FC3C3;"></div>
                            <div style="width: 40px; height: 8px; border-radius: 4px; background-color: rgba(79, 195, 195, 0.3);"></div>
                            <div style="width: 8px; height: 8px; border-radius: 50%; background-color: #4FC3C3;"></div>
                        </div>
                        <h4 style="margin: 0 0 10px 0; font-family: 'Syne', sans-serif; font-size: 20px; font-weight: 700; letter-spacing: -0.02em; color: #f5f5f7;">
                            Select a Hotel to Begin Analysis
                        </h4>
                        <p style="color: #86868b; font-family: 'Inter'; font-size: 14px; line-height: 1.6; max-width: 440px; margin: 0 auto;">
                            Use the dropdown search bar on the left to select any of the <b>{len(props_df)} D.C. hotels</b>. 
                            The system will dynamically construct its competitive set using traffic-aware drivetime constraints, capacity parity gates, and forward-looking pricing correlations.
                        </p>
                    </div>
                """, unsafe_allow_html=True)

    with tab2:
        # ── TAB 2: BLUEPRINT VIEWER & DOWNLOAD ──
        blueprint_path = "Forward_Demand_DC_Blueprint.md"
        if os.path.exists(blueprint_path):
            with open(blueprint_path, "r", encoding="utf-8") as bf:
                blueprint_content = bf.read()
                
            st.markdown("### System Design Specification")
            parts = blueprint_content.split("<!-- BLOCK_")
            if len(parts) >= 6:
                style_content = parts[0]
                header_content = parts[1].split("-->", 1)[1]
                sec1_content = parts[2].split("-->", 1)[1]
                sec2_content = parts[3].split("-->", 1)[1]
                sec3_content = parts[4].split("-->", 1)[1]
                sec4_content = parts[5].split("-->", 1)[1]
                
                # Render stylesheet and top header/metrics row
                st.html(style_content)
                st.html(header_content)
                
                # Render the 4 sections in expandable accordions
                with st.expander("**❶** &nbsp; Strategic Paradigm Shift", expanded=True):
                    st.html(sec1_content)
                    
                with st.expander("**❷** &nbsp; Decoupled System Architecture", expanded=False):
                    st.html(sec2_content)
                    
                with st.expander("**❸** &nbsp; Data Engineering Pipeline (The ETL Funnel)", expanded=False):
                    st.html(sec3_content)
                    
                with st.expander("**❹** &nbsp; Spatial-Economic Decay Funnel", expanded=False):
                    st.html(sec4_content)
            else:
                st.html(blueprint_content)
        else:
            st.warning("Blueprint specification file 'Forward_Demand_DC_Blueprint.md' not found.")
            
else:
    st.info("Please generate the dataset master files by running the backend ETL pipeline script.")
