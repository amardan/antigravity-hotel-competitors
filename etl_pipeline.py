#!/usr/bin/env python3
"""
Antigravity Hotel Competitors: ETL Backend Pipeline (Forward Demand)
Processes market capture, resolves entities, purifies pricing data,
computes Pearson correlation matrices, and generates competitive sets.
"""

import os
import sys
import math
import argparse
import logging
import csv
import random
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError
from typing import Optional, List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential

# ── DATA VALIDATION MODELS (PYDANTIC) ───────────────────────────────

class TripAdvisorHotel(BaseModel):
    raw_id: str
    name: str
    lat: float
    lon: float
    star: float = Field(ge=0.0, le=5.0)
    review_score: float = Field(ge=0.0, le=5.0)
    review_count: int = Field(ge=0)
    capacity: int = Field(ge=0)
    price_tier: str
    image: str
    is_extended_stay: bool
    ta_url: str

class BookingPricing(BaseModel):
    price: float = Field(ge=0.0)


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("ETL_Pipeline")

def load_env():
    """Loads environment variables from .env file."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        logger.info(f"Loading environment from {env_path}")
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    try:
                        key, val = line.split("=", 1)
                        os.environ[key.strip()] = val.strip()
                    except ValueError:
                        pass

# ── JARO-WINKLER FUZZY STRING MATCHING ───────────────────────────────

def jaro_winkler_similarity(s1, s2):
    """Computes Jaro-Winkler similarity between two strings."""
    s1 = s1.strip().lower()
    s2 = s2.strip().lower()
    
    if s1 == s2:
        return 1.0
        
    len1, len2 = len(s1), len(s2)
    if len1 == 0 or len2 == 0:
        return 0.0
        
    # Max distance between matching characters
    match_bound = max(0, max(len1, len2) // 2 - 1)
    
    s1_matches = [False] * len1
    s2_matches = [False] * len2
    
    matches = 0
    transpositions = 0
    
    # Find matching characters
    for i in range(len1):
        start = max(0, i - match_bound)
        end = min(len2, i + match_bound + 1)
        for j in range(start, end):
            if not s2_matches[j] and s1[i] == s2[j]:
                s1_matches[i] = True
                s2_matches[j] = True
                matches += 1
                break
                
    if matches == 0:
        return 0.0
        
    # Count transpositions
    k = 0
    for i in range(len1):
        if s1_matches[i]:
            while not s2_matches[k]:
                k += 1
            if s1[i] != s2[k]:
                transpositions += 1
            k += 1
            
    t = transpositions // 2
    
    # Jaro Similarity
    jaro = (matches / len1 + matches / len2 + (matches - t) / matches) / 3.0
    
    # Winkler prefix scale (p = 0.1, max 4 characters)
    prefix_len = 0
    for i in range(min(4, min(len1, len2))):
        if s1[i] == s2[i]:
            prefix_len += 1
        else:
            break
            
    # Jaro-Winkler Similarity
    jw = jaro + prefix_len * 0.1 * (1.0 - jaro)
    return jw

def clean_canonical_name(name):
    """Converts to lowercase, strips punctuation/special characters, removes noise words."""
    if not name:
        return ""
    name = name.lower()
    
    # Remove punctuation
    for char in [".", ",", "-", "'", "\"", "(", ")", "/", "&", "@", "!", "?"]:
        name = name.replace(char, " ")
        
    # Split into words and filter out hospitality noise words
    noise_words = {
        "hotel", "motel", "inn", "suites", "downtown", "airport", "washington", 
        "dc", "d", "c", "the", "and", "by", "at", "plaza", "resort", "house", 
        "luxury", "boutique", "lodge", "grand", "court", "residence", "club"
    }
    
    words = name.split()
    cleaned_words = [w for w in words if w not in noise_words]
    
    # Sort tokens to handle word order variations (token-sort behavior)
    cleaned_words.sort()
    
    return " ".join(cleaned_words)

# ── HAVERSINE DISTANCE ───────────────────────────────────────────────

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculates straight-line miles between two coordinate pairs."""
    # Earth radius in miles
    R = 3958.8
    
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    
    return R * c

# ── PEARSON CORRELATION ──────────────────────────────────────────────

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

# ── SIMULATION DATA GENERATOR ────────────────────────────────────────

def generate_simulated_data():
    """Generates high-quality simulated dataset of Washington D.C. hotels."""
    logger.info("Generating simulated D.C. hotel database...")
    
    # Base configuration for Washington D.C. core hotels
    # Latitude / longitude center: 38.9072, -77.0369
    hotel_templates = [
        {
            "id": "PROP_DC_001",
            "name": "The River Inn",
            "lat": 38.9015, "lon": -77.0545,
            "star": 3.5, "review_score": 4.2, "review_count": 1245,
            "capacity": 125, "price_tier": "$$", "is_extended_stay": True,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d84074-Reviews-The_River_Inn-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            # Base weekday: corporate/long-stay; Base weekend: moderate leisure
            "wd_base": 240, "we_base": 190, "trend_type": "extended"
        },
        {
            "id": "PROP_DC_002",
            "name": "The Watergate Hotel",
            "lat": 38.8992, "lon": -77.0558,
            "star": 5.0, "review_score": 4.4, "review_count": 2831,
            "capacity": 336, "price_tier": "$$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d84079-Reviews-The_Watergate_Hotel-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=800&q=80",
            "wd_base": 480, "we_base": 510, "trend_type": "luxury"
        },
        {
            "id": "PROP_DC_003",
            "name": "Hotel Washington",
            "lat": 38.8977, "lon": -77.0342,
            "star": 4.5, "review_score": 4.3, "review_count": 1564,
            "capacity": 317, "price_tier": "$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d125345-Reviews-Hotel_Washington-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=800&q=80",
            "wd_base": 340, "we_base": 360, "trend_type": "upscale"
        },
        {
            "id": "PROP_DC_004",
            "name": "The Ritz-Carlton Georgetown",
            "lat": 38.9029, "lon": -77.0601,
            "star": 5.0, "review_score": 4.7, "review_count": 948,
            "capacity": 230, "price_tier": "$$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d255146-Reviews-The_Ritz_Carlton_Georgetown-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "wd_base": 550, "we_base": 580, "trend_type": "luxury"
        },
        {
            "id": "PROP_DC_005",
            "name": "The Dupont Circle Hotel",
            "lat": 38.9099, "lon": -77.0426,
            "star": 4.0, "review_score": 4.3, "review_count": 1812,
            "capacity": 327, "price_tier": "$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d84033-Reviews-The_Dupont_Circle_Hotel-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1596394516093-501ba68a0ba6?auto=format&fit=crop&w=800&q=80",
            "wd_base": 280, "we_base": 290, "trend_type": "upscale"
        },
        {
            "id": "PROP_DC_006",
            "name": "Royal Sonesta Washington DC Dupont Circle",
            "lat": 38.9094, "lon": -77.0456,
            "star": 4.0, "review_score": 4.1, "review_count": 1124,
            "capacity": 335, "price_tier": "$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d224223-Reviews-Royal_Sonesta_Washington_DC_Dupont_Circle-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "wd_base": 260, "we_base": 270, "trend_type": "upscale"
        },
        {
            "id": "PROP_DC_007",
            "name": "Marriott Marquis Washington DC",
            "lat": 38.9042, "lon": -77.0227,
            "star": 4.0, "review_score": 4.2, "review_count": 3412,
            "capacity": 1175, "price_tier": "$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d6523907-Reviews-Marriott_Marquis_Washington_DC-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1445019980597-93fa8acb246c?auto=format&fit=crop&w=800&q=80",
            "wd_base": 310, "we_base": 250, "trend_type": "corporate_large"
        },
        {
            "id": "PROP_DC_008",
            "name": "Hyatt Regency Washington on Capitol Hill",
            "lat": 38.8973, "lon": -77.0105,
            "star": 4.0, "review_score": 4.0, "review_count": 3192,
            "capacity": 838, "price_tier": "$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d84045-Reviews-Hyatt_Regency_Washington_on_Capitol_Hill-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=800&q=80",
            "wd_base": 290, "we_base": 230, "trend_type": "corporate_large"
        },
        {
            "id": "PROP_DC_009",
            "name": "Georgetown Inn",
            "lat": 38.9064, "lon": -77.0628,
            "star": 4.0, "review_score": 4.0, "review_count": 862,
            "capacity": 180, "price_tier": "$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d84039-Reviews-The_Georgetown_Inn-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1498503182468-3b51cbb6cb24?auto=format&fit=crop&w=800&q=80",
            "wd_base": 210, "we_base": 240, "trend_type": "leisure"
        },
        {
            "id": "PROP_DC_010",
            "name": "AKA White House",
            "lat": 38.9002, "lon": -77.0398,
            "star": 4.5, "review_score": 4.5, "review_count": 456,
            "capacity": 141, "price_tier": "$$$$", "is_extended_stay": True,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d2668545-Reviews-AKA_White_House-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80",
            "wd_base": 420, "we_base": 330, "trend_type": "extended"
        },
        {
            "id": "PROP_DC_011",
            "name": "Homewood Suites by Hilton Washington DC Downtown",
            "lat": 38.9044, "lon": -77.0321,
            "star": 3.0, "review_score": 4.2, "review_count": 624,
            "capacity": 175, "price_tier": "$$", "is_extended_stay": True,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d309228-Reviews-Homewood_Suites_by_Hilton_Washington_DC_Downtown-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1568495248636-6432b97bd949?auto=format&fit=crop&w=800&q=80",
            "wd_base": 190, "we_base": 160, "trend_type": "extended"
        },
        {
            "id": "PROP_DC_012",
            "name": "Residence Inn by Marriott Washington DC Downtown",
            "lat": 38.9038, "lon": -77.0326,
            "star": 3.0, "review_score": 4.1, "review_count": 812,
            "capacity": 202, "price_tier": "$$", "is_extended_stay": True,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d84093-Reviews-Residence_Inn_Washington_DC_Downtown-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1618773928121-c32242e63f39?auto=format&fit=crop&w=800&q=80",
            "wd_base": 195, "we_base": 165, "trend_type": "extended"
        },
        {
            "id": "PROP_DC_013",
            "name": "The Line Hotel DC",
            "lat": 38.9229, "lon": -77.0422,
            "star": 4.0, "review_score": 4.2, "review_count": 1421,
            "capacity": 220, "price_tier": "$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d12224535-Reviews-The_Line_Hotel_DC-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1506059612307-2132b1799551?auto=format&fit=crop&w=800&q=80",
            "wd_base": 240, "we_base": 310, "trend_type": "leisure"
        },
        {
            "id": "PROP_DC_014",
            "name": "Omni Shoreham Hotel",
            "lat": 38.9248, "lon": -77.0520,
            "star": 4.0, "review_score": 4.1, "review_count": 4212,
            "capacity": 838, "price_tier": "$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d84059-Reviews-Omni_Shoreham_Hotel-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1455587734955-081b22074882?auto=format&fit=crop&w=800&q=80",
            "wd_base": 250, "we_base": 290, "trend_type": "leisure"
        },
        {
            "id": "PROP_DC_015",
            "name": "YOTEL Washington DC (Liaison Capitol Hill)",
            "lat": 38.8971, "lon": -77.0118,
            "star": 4.0, "review_score": 4.0, "review_count": 2135,
            "capacity": 378, "price_tier": "$$$", "is_extended_stay": False,
            "ta_url": "https://www.tripadvisor.com/Hotel_Review-g28970-d84046-Reviews-YOTEL_Washington_DC_Formerly_Liaison-Washington_DC.html",
            "image": "https://images.unsplash.com/photo-1540518614846-7eded433c457?auto=format&fit=crop&w=800&q=80",
            "wd_base": 230, "we_base": 210, "trend_type": "corporate_large"
        }
    ]
    
    # Programmatically expand dataset to cover 60 properties for D.C. coverage
    adjectives = ["Grand", "Capital", "Beacon", "Monument", "Potomac", "National", "District", "Presidents", "Federal", "Constitutional", "Embassy", "Union", "City Center", "Dupont", "Georgetown"]
    brands = ["Marriott", "Hilton", "Hyatt", "Sheraton", "Westin", "Crowne Plaza", "AC Hotel", "Conrad", "InterContinental", "Sofitel", "St. Regis", "Kimpton", "Fairmont", "Four Seasons", "W Hotel"]
    types = ["Hotel", "Inn", "Suites", "Residences", "Plaza", "Lodge"]
    
    random.seed(42)
    for i in range(16, 61):
        adj = random.choice(adjectives)
        brand = random.choice(brands)
        t = random.choice(types)
        name = f"{adj} {brand} {t}"
        while any(h["name"] == name for h in hotel_templates):
            adj = random.choice(adjectives)
            brand = random.choice(brands)
            t = random.choice(types)
            name = f"{adj} {brand} {t}"
            
        lat = 38.9072 + random.uniform(-0.035, 0.035)
        lon = -77.0369 + random.uniform(-0.045, 0.045)
        star = random.choice([3.0, 3.5, 4.0, 4.5, 5.0])
        review_score = round(random.uniform(3.7, 4.8), 1)
        review_count = random.randint(150, 4500)
        capacity = random.randint(70, 950)
        
        price_tier = "$$"
        if star >= 4.5:
            price_tier = "$$$$"
        elif star >= 4.0:
            price_tier = "$$$"
            
        is_extended_stay = random.choice([True, False])
        trend_type = random.choice(["luxury", "upscale", "corporate_large", "extended", "leisure"])
        if is_extended_stay:
            trend_type = "extended"
        elif star == 5.0:
            trend_type = "luxury"
        elif capacity > 500:
            trend_type = "corporate_large"
            
        wd_base = random.randint(180, 520)
        we_base = random.randint(160, 480)
        
        hotel_templates.append({
            "id": f"PROP_DC_{i:03d}",
            "name": name,
            "lat": round(lat, 5), "lon": round(lon, 5),
            "star": star, "review_score": review_score, "review_count": review_count,
            "capacity": capacity, "price_tier": price_tier, "is_extended_stay": is_extended_stay,
            "ta_url": f"https://www.tripadvisor.com/Search?q={name.replace(' ', '+')}",
            "image": random.choice([
                "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
                "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=800&q=80",
                "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=800&q=80",
                "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
                "https://images.unsplash.com/photo-1596394516093-501ba68a0ba6?auto=format&fit=crop&w=800&q=80",
                "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
                "https://images.unsplash.com/photo-1445019980597-93fa8acb246c?auto=format&fit=crop&w=800&q=80",
                "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=800&q=80",
                "https://images.unsplash.com/photo-1498503182468-3b51cbb6cb24?auto=format&fit=crop&w=800&q=80",
                "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80"
            ]),
            "wd_base": wd_base, "we_base": we_base, "trend_type": trend_type
        })
        
    properties = []
    
    # Seasonal multipliers (Q1: winter dip, Q2: spring peak, Q3: summer flat, Q4: autumn peak)
    # Different profiles will have slightly different trajectories
    seasonal_profiles = {
        "luxury": {
            "wd": [0.85, 1.25, 0.95, 1.15],
            "we": [0.88, 1.28, 1.05, 1.18]
        },
        "upscale": {
            "wd": [0.82, 1.22, 0.92, 1.12],
            "we": [0.85, 1.25, 1.02, 1.15]
        },
        "corporate_large": {
            "wd": [0.80, 1.25, 0.85, 1.20],
            "we": [0.82, 1.10, 0.90, 1.15]
        },
        "extended": {
            "wd": [0.90, 1.15, 0.95, 1.10],
            "we": [0.92, 1.12, 0.98, 1.08]
        },
        "leisure": {
            "wd": [0.75, 1.10, 0.95, 1.12],
            "we": [0.80, 1.35, 1.15, 1.28]
        }
    }
    
    for template in hotel_templates:
        p = seasonal_profiles[template["trend_type"]]
        
        # Generate the price vectors with a tiny bit of random noise (to make them look real)
        noise = lambda: random.uniform(0.97, 1.03)
        
        wd_prices = [round(template["wd_base"] * mult * noise(), 2) for mult in p["wd"]]
        we_prices = [round(template["we_base"] * mult * noise(), 2) for mult in p["we"]]
        
        properties.append({
            "property_id": template["id"],
            "resolved_name": template["name"],
            "latitude": template["lat"],
            "longitude": template["lon"],
            "star_rating": template["star"],
            "review_score": template["review_score"],
            "review_count": template["review_count"],
            "capacity": template["capacity"],
            "price_tier": template["price_tier"],
            "hero_image_url": template["image"],
            "is_extended_stay": template["is_extended_stay"],
            "ta_url": template["ta_url"],
            
            # Weekday Q1-Q4
            "price_wd_q1": wd_prices[0],
            "price_wd_q2": wd_prices[1],
            "price_wd_q3": wd_prices[2],
            "price_wd_q4": wd_prices[3],
            
            # Weekend Q1-Q4
            "price_we_q1": we_prices[0],
            "price_we_q2": we_prices[1],
            "price_we_q3": we_prices[2],
            "price_we_q4": we_prices[3]
        })
        
    return properties

# ── DUMMY DRIVETIME / DISTANCE MATRIX FALLBACK ───────────────────────

def calculate_drivetime_fallback(dist_miles):
    """Calculates fallback traffic-aware drivetime in minutes based on distance."""
    # Base travel speed 25 mph -> 2.4 minutes per mile
    # Add a random congestion factor between 1.1 and 1.6
    congestion = random.uniform(1.1, 1.6)
    drivetime = dist_miles * 2.4 * congestion
    
    # Add a base signal delay
    drivetime += random.uniform(1.0, 3.0)
    
    return round(drivetime, 1)

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def query_google_maps_matrix(subj, comps, api_key):
    """Queries Google Maps Distance Matrix API. Returns dict of competitor_id -> drivetime_mins."""
    if not api_key:
        logger.warning("No Google Maps API key provided. Using Haversine/Speed fallback.")
        return None
        
    try:
        import requests
        origins = "|".join([f"{c['latitude']},{c['longitude']}" for c in comps])
        destination = f"{subj['latitude']},{subj['longitude']}"
        
        url = (
            "https://maps.googleapis.com/maps/api/distancematrix/json"
            f"?origins={origins}&destinations={destination}"
            "&departure_time=now&traffic_model=best_guess"
            f"&key={api_key}"
        )
        
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data.get("status") == "OK":
            results = {}
            rows = data.get("rows", [])
            for idx, row in enumerate(rows):
                elements = row.get("elements", [])
                if elements and elements[0].get("status") == "OK":
                    # duration_in_traffic is preferred, fallback to duration
                    element = elements[0]
                    duration_sec = element.get("duration_in_traffic", element.get("duration", {})).get("value", 0)
                    drivetime_min = round(duration_sec / 60.0, 1)
                    results[comps[idx]["property_id"]] = drivetime_min
                else:
                    results[comps[idx]["property_id"]] = None
            return results
        else:
            logger.error(f"Google Maps Matrix API Error: {data.get('status')}")
            return None
    except Exception as e:
        logger.error(f"Failed to query Google Maps Matrix: {str(e)}")
        return None

# ── SCRAPING CORE (APIFY API INTEGRATION) ────────────────────────────

def run_live_scraping():
    """Executes market capture and pricing node retrieval via Apify."""
    logger.info("Executing live scraping via Apify...")
    
    # Load APIFY Client
    apify_token = os.getenv("APIFY_API_TOKEN")
    if not apify_token:
        logger.critical("APIFY_API_TOKEN is missing in .env! Cannot run live scraping.")
        sys.exit(1)
        
    try:
        from apify_client import ApifyClient
    except ImportError:
        logger.critical("apify-client package not found! Please run 'pip install apify-client'")
        sys.exit(1)
        
    client = ApifyClient(apify_token)
    
    # 1. Network Discovery: TripAdvisor
    # Actor ID: dbEyMBriog95Fv8CW
    logger.info("Starting TripAdvisor discovery run...")
    ta_input = {
        "query": "Washington DC",
        "includeHotels": True,
        "includeRestaurants": False,
        "includeAttractions": False,
        "maxItemsPerQuery": 50, # Limit to 50 for budget
        "language": "en",
        "currency": "USD"
    }
    ta_run = client.actor("dbEyMBriog95Fv8CW").call(run_input=ta_input)
    ta_items = list(client.dataset(ta_run["defaultDatasetId"]).iterate_items())
    logger.info(f"Discovered {len(ta_items)} raw items from TripAdvisor.")
    
    # Filter to Hotels
    discovered_hotels = []
    for item in ta_items:
        if item.get("type") == "HOTEL" and item.get("name"):
            coords = item.get("latitude"), item.get("longitude")
            if not coords[0] or not coords[1]:
                # Try getting coordinates from hierarchy or geometry if available
                location = item.get("location", {})
                lat = location.get("lat") or location.get("latitude")
                lon = location.get("lon") or location.get("longitude")
                if lat and lon:
                    coords = (float(lat), float(lon))
                else:
                    continue
            
            # Map review score and review count
            review_score = item.get("rating")
            if review_score is not None:
                review_score = float(review_score)
            else:
                review_score = 4.0 # default
                
            review_count = item.get("numberOfReviews")
            if review_count is not None:
                review_count = int(review_count)
            else:
                review_count = 100
                
            # Star rating extraction
            star_rating = item.get("hotelClass")
            if star_rating is not None:
                star_rating = float(star_rating)
            else:
                star_rating = 4.0
                
            # Capacity extraction (room count)
            # TripAdvisor doesn't always return capacity directly, default to 150 if missing
            capacity = item.get("roomCount") or 150
            
            # Price tier
            price_tier = item.get("priceRange") or "$$$"
            
            # Hero image
            hero_image = item.get("thumbnail") or "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80"
            if isinstance(hero_image, list) and hero_image:
                hero_image = hero_image[0]
                
            try:
                hotel_obj = TripAdvisorHotel(**{
                    "raw_id": str(item.get("id")),
                    "name": str(item.get("name")),
                    "lat": float(coords[0]),
                    "lon": float(coords[1]),
                    "star": float(star_rating),
                    "review_score": float(review_score),
                    "review_count": int(review_count),
                    "capacity": int(capacity),
                    "price_tier": str(price_tier),
                    "image": str(hero_image),
                    "is_extended_stay": "extended" in str(item.get("name", "")).lower() or "residence" in str(item.get("name", "")).lower(),
                    "ta_url": str(item.get("website") or f"https://www.tripadvisor.com/Search?q={str(item.get('name')).replace(' ', '+')}")
                })
                discovered_hotels.append(hotel_obj.model_dump())
            except ValidationError as e:
                logger.warning(f"Data validation failed for hotel {item.get('name')}: {e}")
            
    logger.info(f"Discovered {len(discovered_hotels)} valid hotels with coordinates.")
    
    # 2. Dynamic Quarterly Temporal Matrix: Booking.com
    # Due to budget constraints, we limit the number of properties to query to 10
    # we take the top 10 hotels with the highest review counts as our pilot set.
    discovered_hotels = sorted(discovered_hotels, key=lambda x: x["review_count"], reverse=True)[:10]
    logger.info(f"Pilot set limited to top 10 hotels: {[h['name'] for h in discovered_hotels]}")
    
    # Defining the 8 specific temporal windows over the next year (2026/2027)
    # Weekdays: checkin Tuesday, checkout Thursday
    # Weekends: checkin Friday, checkout Sunday
    # Second week of each quarter
    dates = [
        # Q1: 2026-07-07 to 07-09 (Simulating a Q1 window)
        {"quarter": "q1", "type": "wd", "checkin": "2026-07-07", "checkout": "2026-07-09"},
        {"quarter": "q1", "type": "we", "checkin": "2026-07-10", "checkout": "2026-07-12"},
        # Q2: 2026-10-06 to 10-08
        {"quarter": "q2", "type": "wd", "checkin": "2026-10-06", "checkout": "2026-10-08"},
        {"quarter": "q2", "type": "we", "checkin": "2026-10-09", "checkout": "2026-10-11"},
        # Q3: 2027-01-05 to 01-07
        {"quarter": "q3", "type": "wd", "checkin": "2027-01-05", "checkout": "2027-01-07"},
        {"quarter": "q3", "type": "we", "checkin": "2027-01-08", "checkout": "2027-01-10"},
        # Q4: 2027-04-06 to 04-08
        {"quarter": "q4", "type": "wd", "checkin": "2027-04-06", "checkout": "2027-04-08"},
        {"quarter": "q4", "type": "we", "checkin": "2027-04-09", "checkout": "2027-04-11"},
    ]
    
    # Store hotel pricing nodes
    # Structure: hotel_idx -> pricing_key (e.g. price_wd_q1) -> price
    hotel_pricing = {i: {} for i in range(len(discovered_hotels))}
    
    # Due to budget constraints (MAX_DATE_WINDOWS in .env might limit us), we respect that limit if configured
    max_windows = int(os.getenv("MAX_DATE_WINDOWS", "8"))
    dates_to_query = dates[:max_windows]
    
    logger.info(f"Querying Booking.com across {len(dates_to_query)} temporal windows...")
    
    for date_node in dates_to_query:
        q_key = f"price_{date_node['type']}_{date_node['quarter']}"
        logger.info(f"Running Booking.com scraper for {date_node['quarter'].upper()} {date_node['type'].upper()} ({date_node['checkin']} to {date_node['checkout']})...")
        
        # We search Booking.com by constructing direct URLs containing the destination ID of Washington D.C. (dest_id=20021296)
        # to bypass autocomplete errors
        start_urls = []
        for hotel in discovered_hotels:
            # We search specifically for the hotel in DC
            search_query = f"{hotel['name']} Washington DC"
            url = f"https://www.booking.com/searchresults.html?ss={search_query.replace(' ', '+')}&dest_id=20021296&dest_type=city"
            start_urls.append({"url": url})
            
        booking_input = {
            "startUrls": start_urls,
            "checkIn": date_node["checkin"],
            "checkOut": date_node["checkout"],
            "currency": "USD",
            "language": "en-gb", # Use en-gb for star ratings
            "maxItems": len(discovered_hotels)
        }
        
        try:
            # Actor ID: oeiQgfg5fsmIJB7Cn
            booking_run = client.actor("oeiQgfg5fsmIJB7Cn").call(run_input=booking_input)
            booking_items = list(client.dataset(booking_run["defaultDatasetId"]).iterate_items())
            logger.info(f"Scraped {len(booking_items)} pricing details from Booking.com.")
            
            # Record linkage to match Booking.com scraped items to our TripAdvisor pilot hotels
            for b_item in booking_items:
                b_name = b_item.get("name")
                b_lat = b_item.get("latitude") or b_item.get("lat")
                b_lon = b_item.get("longitude") or b_item.get("lng")
                b_price_str = b_item.get("price") or b_item.get("rawPrice")
                
                if not b_name or not b_price_str:
                    continue
                    
                # Clean price float
                try:
                    # Strip currency symbols and commas
                    if isinstance(b_price_str, str):
                        clean_price = float(b_price_str.replace("$", "").replace(",", "").strip())
                    else:
                        clean_price = float(b_price_str)
                    
                    bp = BookingPricing(price=clean_price)
                    clean_price = bp.price
                except (ValueError, ValidationError):
                    continue
                
                # Perform 3-pass record linkage on this booking item against TripAdvisor pilot hotels
                best_match_idx = None
                best_match_score = 0.0
                
                for idx, hotel in enumerate(discovered_hotels):
                    # Pass 1: Coordinates (Must be within 50m)
                    h_dist_m = haversine_distance(hotel["lat"], hotel["lon"], float(b_lat), float(b_lon)) * 1609.344 # miles to meters
                    
                    if h_dist_m <= 50.0:
                        best_match_idx = idx
                        break
                        
                    # Pass 2 & 3: Canonical normalization & Fuzzy sorting
                    b_cleaned = clean_canonical_name(b_name)
                    h_cleaned = clean_canonical_name(hotel["name"])
                    
                    score = jaro_winkler_similarity(b_cleaned, h_cleaned)
                    if score >= 0.92 and score > best_match_score:
                        best_match_score = score
                        best_match_idx = idx
                        
                if best_match_idx is not None:
                    # Match found, record the price
                    hotel_pricing[best_match_idx][q_key] = clean_price
                    logger.info(f"Linked '{b_name}' to TripAdvisor '{discovered_hotels[best_match_idx]['name']}' | Price: ${clean_price}")
                    
                    # Extract image url from booking item and assign to hotel
                    b_image = (
                        b_item.get("imageUrl") or
                        b_item.get("image") or
                        b_item.get("mainImage") or
                        b_item.get("image_url")
                    )
                    if not b_image:
                        for list_key in ["images", "photos", "imageUrls"]:
                            lst = b_item.get(list_key)
                            if lst and isinstance(lst, list) and len(lst) > 0:
                                item0 = lst[0]
                                if isinstance(item0, dict):
                                    b_image = item0.get("url") or item0.get("image") or item0.get("imageUrl")
                                elif isinstance(item0, str):
                                    b_image = item0
                                if b_image:
                                    break
                    
                    if b_image:
                        discovered_hotels[best_match_idx]["image"] = b_image
        except Exception as e:
            logger.error(f"Error executing Booking.com scraping run: {str(e)}")
            
    # Combine metadata and pricing
    properties = []
    for idx, hotel in enumerate(discovered_hotels):
        p_data = hotel_pricing[idx]
        
        # Check drop constraint: missing > 20% of the 8 nodes (more than 1 point missing out of 8, or more than 1 out of max_windows queried)
        missing_count = sum(1 for date_node in dates_to_query if f"price_{date_node['type']}_{date_node['quarter']}" not in p_data)
        missing_ratio = missing_count / len(dates_to_query) if dates_to_query else 1.0
        
        if missing_ratio > 0.20:
            logger.warning(f"Dropping hotel '{hotel['name']}' due to missing pricing nodes ({missing_count}/{len(dates_to_query)})")
            continue
            
        # Fill missing values using linear interpolation or average
        for date_node in dates:
            k = f"price_{date_node['type']}_{date_node['quarter']}"
            if k not in p_data:
                # Basic fallback: average of other available values for same type
                available_values = [p_data[other_k] for other_k in p_data if other_k.startswith(f"price_{date_node['type']}")]
                if available_values:
                    p_data[k] = sum(available_values) / len(available_values)
                else:
                    # Absolute fallback
                    p_data[k] = 200.0
                    
        # Outlier Smoothing (Z-Score Core)
        # Compare prices across quarters and smooth if Z > 2.5
        for t_type in ["wd", "we"]:
            quarters = ["q1", "q2", "q3", "q4"]
            prices = [p_data[f"price_{t_type}_{q}"] for q in quarters]
            mean = sum(prices) / 4.0
            std_dev = math.sqrt(sum((x - mean) ** 2 for x in prices) / 4.0)
            
            if std_dev > 0:
                for q_idx, q in enumerate(quarters):
                    k = f"price_{t_type}_{q}"
                    z = abs(p_data[k] - mean) / std_dev
                    if z > 2.5:
                        logger.info(f"Outlier detected for {hotel['name']} {t_type} {q.upper()} (${p_data[k]}). Interpolating...")
                        # Interpolate from adjacent quarters
                        adj_indices = [i for i in [q_idx - 1, q_idx + 1] if 0 <= i < 4]
                        p_data[k] = sum(prices[i] for i in adj_indices) / len(adj_indices)
                        
        properties.append({
            "property_id": f"PROP_DC_{idx+1:03d}",
            "resolved_name": hotel["name"],
            "latitude": hotel["lat"],
            "longitude": hotel["lon"],
            "star_rating": hotel["star"],
            "review_score": hotel["review_score"],
            "review_count": hotel["review_count"],
            "capacity": hotel["capacity"],
            "price_tier": hotel["price_tier"],
            "hero_image_url": hotel["image"],
            "is_extended_stay": hotel["is_extended_stay"],
            "ta_url": hotel["ta_url"],
            
            # Weekday Q1-Q4
            "price_wd_q1": p_data["price_wd_q1"],
            "price_wd_q2": p_data["price_wd_q2"],
            "price_wd_q3": p_data["price_wd_q3"],
            "price_wd_q4": p_data["price_wd_q4"],
            
            # Weekend Q1-Q4
            "price_we_q1": p_data["price_we_q1"],
            "price_we_q2": p_data["price_we_q2"],
            "price_we_q3": p_data["price_we_q3"],
            "price_we_q4": p_data["price_we_q4"]
        })
        
    return properties

# ── GOOGLE PLACES API ENRICHMENT ─────────────────────────────────────

def enrich_properties_with_google_places(properties, api_key):
    """
    Enriches properties list with real-time coordinates, review score, review count,
    and high-quality photo URLs from Google Places Text Search.
    Uses seen_place_ids to prevent multiple simulated hotels from matching the same real place.
    """
    if not api_key:
        logger.warning("No Google Maps API key provided. Skipping Google Places enrichment.")
        return properties

    logger.info(f"Enriching {len(properties)} properties with Google Places API...")
    import requests

    seen_place_ids = set()
    enriched_count = 0

    for idx, p in enumerate(properties):
        name = p["resolved_name"]
        # Add "Washington DC" to focus the search locally
        query = f"{name}, Washington DC"
        url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
        params = {
            "query": query,
            "key": api_key
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            status = data.get("status")

            if status == "OK" and data.get("results"):
                results = data["results"]
                
                # Deduplication pass: find the first result with a seen_place_id we haven't matched yet
                selected_result = None
                for res in results:
                    place_id = res.get("place_id")
                    if place_id and place_id not in seen_place_ids:
                        selected_result = res
                        seen_place_ids.add(place_id)
                        break

                if not selected_result:
                    # If all results in the list were already claimed, fall back to the first result
                    # but log a warning, or just use it. To prevent overlap, if all are claimed,
                    # we should fall back to the simulated/original values!
                    logger.warning(f"All Places API results for '{name}' were already claimed by other hotels. Falling back to simulated/scraped values.")
                    continue

                # Enrich with the selected result
                # Latitude & Longitude
                loc = selected_result.get("geometry", {}).get("location", {})
                if loc.get("lat") and loc.get("lng"):
                    p["latitude"] = round(loc["lat"], 5)
                    p["longitude"] = round(loc["lng"], 5)

                # Rating / review score
                if "rating" in selected_result:
                    p["review_score"] = float(selected_result["rating"])

                # Review count
                if "user_ratings_total" in selected_result:
                    p["review_count"] = int(selected_result["user_ratings_total"])

                # Photos -> Photo reference -> Photo URL
                photos = selected_result.get("photos", [])
                if photos:
                    photo_ref = photos[0].get("photo_reference")
                    if photo_ref:
                        p["hero_image_url"] = (
                            f"https://maps.googleapis.com/maps/api/place/photo"
                            f"?maxwidth=800&photoreference={photo_ref}"
                        )

                logger.info(f"[{idx+1}/{len(properties)}] Enriched '{name}' -> Google Place: '{selected_result.get('name')}' "
                            f"(Lat: {p['latitude']}, Lng: {p['longitude']}, Rating: {p['review_score']}, Reviews: {p['review_count']})")
                enriched_count += 1
            else:
                logger.warning(f"[{idx+1}/{len(properties)}] Google Places returned status '{status}' for '{name}'. Using original values.")
        except Exception as e:
            logger.error(f"[{idx+1}/{len(properties)}] Error querying Places API for '{name}': {str(e)}")

    logger.info(f"Successfully enriched {enriched_count}/{len(properties)} properties from Google Places API.")
    return properties

# ── ALGORITHMIC SCORING FUNNEL & COMP SET MATRIX ─────────────────────

def compute_competitor_sets(properties, google_maps_api_key):
    """Executes multi-stage exclusionary funnel to isolate Top 10 competitors per hotel."""
    logger.info("Computing algorithmic competitor sets...")
    
    comp_sets = []
    
    for subject in properties:
        sub_id = subject["property_id"]
        logger.info(f"Processing competitor set for subject: {subject['resolved_name']}")
        
        candidates = []
        
        # Find candidates
        for comp in properties:
            comp_id = comp["property_id"]
            if sub_id == comp_id:
                continue
                
            # Gate 1: Haversine Distance (straight-line <= 6 miles)
            dist_miles = haversine_distance(
                subject["latitude"], subject["longitude"],
                comp["latitude"], comp["longitude"]
            )
            if dist_miles > 6.0:
                continue
                
            # Gate 3: Categorical Gate (Star rating parity within +/- 1.0)
            star_diff = abs(subject["star_rating"] - comp["star_rating"])
            if star_diff > 1.0:
                continue
                
            # Extended stay matching flag
            if subject["is_extended_stay"] != comp["is_extended_stay"]:
                continue
                
            # Gate 4: Capacity Gate (+/- 50% deviation)
            capacity_diff_ratio = abs(subject["capacity"] - comp["capacity"]) / subject["capacity"]
            if capacity_diff_ratio > 0.50:
                continue
                
            # Gate 5: Demand Alignment (Pearson r)
            # Weekday price vector (Q1-Q4)
            sub_wd_vec = [subject[f"price_wd_q{i}"] for i in range(1, 5)]
            comp_wd_vec = [comp[f"price_wd_q{i}"] for i in range(1, 5)]
            r_wd = pearson_correlation(sub_wd_vec, comp_wd_vec)
            
            # Weekend price vector (Q1-Q4)
            sub_we_vec = [subject[f"price_we_q{i}"] for i in range(1, 5)]
            comp_we_vec = [comp[f"price_we_q{i}"] for i in range(1, 5)]
            r_we = pearson_correlation(sub_we_vec, comp_we_vec)
            
            # Exclude properties with negative correlation (inverse trajectories)
            if r_wd < 0.0 or r_we < 0.0:
                continue
                
            candidates.append({
                "comp_id": comp_id,
                "comp_obj": comp,
                "distance_miles": round(dist_miles, 2),
                "r_wd": r_wd,
                "r_we": r_we
            })
            
        if not candidates:
            logger.warning(f"No candidate competitors survived the initial filters for {subject['resolved_name']}")
            continue
            
        # Gate 2: Traffic-Aware Drivetime Gate (computed FROM competitor TO subject)
        # Try Google Maps API, fallback to Haversine/Speed formula if API fails or is not config
        comp_objs = [c["comp_obj"] for c in candidates]
        google_drivetimes = query_google_maps_matrix(subject, comp_objs, google_maps_api_key)
        
        filtered_candidates = []
        for cand in candidates:
            c_id = cand["comp_id"]
            drivetime = None
            
            if google_drivetimes and c_id in google_drivetimes and google_drivetimes[c_id] is not None:
                drivetime = google_drivetimes[c_id]
            else:
                drivetime = calculate_drivetime_fallback(cand["distance_miles"])
                
            # Drop properties > 15 mins away
            if drivetime > 15.0:
                continue
                
            cand["drivetime_mins"] = drivetime
            filtered_candidates.append(cand)
            
        # Gate 6: Blended Composite Score
        scored_candidates = []
        for cand in filtered_candidates:
            # Proximity score: closer is better (1.0 at 0 min, 0.0 at 15 min)
            proximity_score = max(0.0, 1.0 - (cand["drivetime_mins"] / 15.0))
            
            # Blended weight: 40% proximity, 30% weekday Pearson, 30% weekend Pearson
            composite = (0.40 * proximity_score) + (0.30 * cand["r_wd"]) + (0.30 * cand["r_we"])
            
            cand["composite_score"] = round(composite, 4)
            scored_candidates.append(cand)
            
        # Sort descending by composite score and take top 10
        scored_candidates.sort(key=lambda x: x["composite_score"], reverse=True)
        top_10 = scored_candidates[:10]
        
        for rank, cand in enumerate(top_10, 1):
            comp_sets.append({
                "subject_id": sub_id,
                "competitor_id": cand["comp_id"],
                "rank_position": rank,
                "distance_miles": cand["distance_miles"],
                "drivetime_mins": cand["drivetime_mins"],
                "composite_score": cand["composite_score"]
            })
            
    return comp_sets

# ── EXPORT ENGINE ────────────────────────────────────────────────────

def export_to_csv(properties, comp_sets):
    """Writes results to properties_master.csv and precomputed_comps.csv."""
    logger.info("Exporting results to CSV delivery files...")
    
    # 1. Properties Master
    prop_file = "properties_master.csv"
    prop_headers = [
        "property_id", "resolved_name", "latitude", "longitude", "star_rating",
        "review_score", "review_count", "capacity", "price_tier", "hero_image_url",
        "is_extended_stay", "ta_url",
        "price_wd_q1", "price_wd_q2", "price_wd_q3", "price_wd_q4",
        "price_we_q1", "price_we_q2", "price_we_q3", "price_we_q4"
    ]
    with open(prop_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=prop_headers)
        writer.writeheader()
        for p in properties:
            writer.writerow(p)
            
    # 2. Competitor Sets Matrix
    comp_file = "precomputed_comps.csv"
    comp_headers = [
        "subject_id", "competitor_id", "rank_position", "distance_miles",
        "drivetime_mins", "composite_score"
    ]
    with open(comp_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=comp_headers)
        writer.writeheader()
        for c in comp_sets:
            writer.writerow(c)
            
    logger.info(f"Successfully generated '{prop_file}' ({len(properties)} rows)")
    logger.info(f"Successfully generated '{comp_file}' ({len(comp_sets)} rows)")

# ── MAIN EXECUTION ───────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Antigravity Hotel Competitors: ETL Backend")
    parser.add_argument("--simulate", action="store_true", help="Generate simulated high-quality DC data instead of scraping live")
    parser.add_argument("--skip-places", action="store_true", help="Skip Google Places API enrichment")
    args = parser.parse_args()
    
    load_env()
    google_maps_api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    
    if args.simulate:
        properties = generate_simulated_data()
    else:
        properties = run_live_scraping()
        
    if not properties:
        logger.error("No properties fetched or generated. Aborting ETL.")
        sys.exit(1)
        
    # Enrich properties with Google Places details if key is present and not skipped
    if google_maps_api_key and not args.skip_places:
        properties = enrich_properties_with_google_places(properties, google_maps_api_key)
        
    comp_sets = compute_competitor_sets(properties, google_maps_api_key)
    
    # Export results in the active workspace
    export_to_csv(properties, comp_sets)
    logger.info("ETL pipeline execution complete.")

if __name__ == "__main__":
    main()
