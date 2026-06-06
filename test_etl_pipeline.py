import pytest
from etl_pipeline import (
    jaro_winkler_similarity,
    clean_canonical_name,
    haversine_distance,
    pearson_correlation
)

def test_jaro_winkler_similarity():
    assert jaro_winkler_similarity("hotel", "hotel") == 1.0
    assert jaro_winkler_similarity("hotel", "motel") > 0.8
    assert jaro_winkler_similarity("", "hotel") == 0.0

def test_clean_canonical_name():
    # clean_canonical_name drops noise words ("the", "hotel", "washington", "dc")
    # and sorts the remaining words.
    assert clean_canonical_name("The River Hotel Washington DC!") == "river"
    
    # "ritz-carlton" becomes "ritz carlton", then sorted -> "carlton ritz"
    assert clean_canonical_name("The Ritz-Carlton") == "carlton ritz"
    
    assert clean_canonical_name("") == ""

def test_haversine_distance():
    lat1, lon1 = 38.9072, -77.0369
    lat2, lon2 = 38.9072, -77.0369
    # Same point should be 0 distance
    assert haversine_distance(lat1, lon1, lat2, lon2) == 0.0
    
    # 1 degree of latitude is ~69 miles
    lat3 = 39.9072
    dist = haversine_distance(lat1, lon1, lat3, lon1)
    assert 68.0 < dist < 70.0

def test_pearson_correlation():
    v1 = [1, 2, 3, 4]
    v2 = [2, 4, 6, 8]
    assert pearson_correlation(v1, v2) == 1.0
    
    v3 = [4, 3, 2, 1]
    assert pearson_correlation(v1, v3) == -1.0
    
    assert pearson_correlation([1], [2]) == 0.0
    assert pearson_correlation([], []) == 0.0
