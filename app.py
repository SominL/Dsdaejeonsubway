#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
대전 여행 맞춤 추천 시스템 - Flask API 서버
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import numpy as np
import random
import math
import os
from typing import Dict, List, Optional, Tuple

app = Flask(__name__)
CORS(app)

# 전역 변수: 중복 방지를 위한 전체 방문 장소 추적
global_visited_pois = set()

def reset_global_visited_pois():
    """새로운 추천 시작 시 전역 방문 장소 초기화"""
    global global_visited_pois
    global_visited_pois = set()

# 상수 정의
BASE_STAY_TIME = {
    "CE7": 90,   # 카페: 90분
    "FD6": 90,   # 음식점: 90분
    "SP7": 120,  # 쇼핑: 120분
    "CT1": 150,  # 문화시설: 150분
    "AT4": 120   # 관광명소: 120분
}

TRANSPORT_SPEED = {
    "도보형": 4,
    "대중교통형": 25,
    "자가용형": 30
}

PACE_MULTIPLIERS = {
    "빠른형": 0.8,
    "기본형": 1.0,
    "여유형": 1.2
}

TRANSPORT_HUBS = {
    "중구": {"name": "대전역", "lng": 127.4350, "lat": 36.3315, "radius_km": 3.0},
    "서구": {"name": "서대전역", "lng": 127.4039, "lat": 36.3226, "radius_km": 3.0}, 
    "유성구": {"name": "유성시외버스터미널", "lng": 127.3347, "lat": 36.3556, "radius_km": 3.0},
    "동구": {"name": "대전복합터미널", "lng": 127.4374, "lat": 36.3515, "radius_km": 3.0},
    "대덕구": {"name": "신탄진역", "lng": 127.4280, "lat": 36.4501, "radius_km": 3.0}
}

TIME_BUDGETS = {
    "당일치기": {"1일차": 480},
    "1박2일": {"1일차": 480, "2일차": 420},
    "2박3일": {"1일차": 480, "2일차": 540, "3일차": 420},
    "3박4일": {"1일차": 480, "2일차": 540, "3일차": 540, "4일차": 360}
}

TRANSITION_MATRICES = {
    "맛집형": {
        "CE7": {"CE7": 0.10, "FD6": 0.48, "SP7": 0.12, "CT1": 0.12, "AT4": 0.18},
        "FD6": {"CE7": 0.25, "FD6": 0.26, "SP7": 0.16, "CT1": 0.17, "AT4": 0.16},
        "SP7": {"CE7": 0.12, "FD6": 0.44, "SP7": 0.18, "CT1": 0.12, "AT4": 0.14},
        "CT1": {"CE7": 0.12, "FD6": 0.40, "SP7": 0.08, "CT1": 0.12, "AT4": 0.28},
        "AT4": {"CE7": 0.28, "FD6": 0.35, "SP7": 0.12, "CT1": 0.15, "AT4": 0.10}
    },
    "경유형": {
        "CE7": {"CE7": 0.08, "FD6": 0.38, "SP7": 0.28, "CT1": 0.12, "AT4": 0.14},
        "FD6": {"CE7": 0.12, "FD6": 0.26, "SP7": 0.32, "CT1": 0.15, "AT4": 0.15},
        "SP7": {"CE7": 0.08, "FD6": 0.38, "SP7": 0.28, "CT1": 0.14, "AT4": 0.12},
        "CT1": {"CE7": 0.10, "FD6": 0.22, "SP7": 0.28, "CT1": 0.20, "AT4": 0.20},
        "AT4": {"CE7": 0.10, "FD6": 0.24, "SP7": 0.30, "CT1": 0.20, "AT4": 0.16}
    },
    "쇼핑형": {
        "CE7": {"CE7": 0.08, "FD6": 0.38, "SP7": 0.38, "CT1": 0.10, "AT4": 0.06},
        "FD6": {"CE7": 0.16, "FD6": 0.18, "SP7": 0.46, "CT1": 0.14, "AT4": 0.06},
        "SP7": {"CE7": 0.10, "FD6": 0.30, "SP7": 0.36, "CT1": 0.14, "AT4": 0.10},
        "CT1": {"CE7": 0.12, "FD6": 0.28, "SP7": 0.32, "CT1": 0.14, "AT4": 0.14},
        "AT4": {"CE7": 0.22, "FD6": 0.24, "SP7": 0.28, "CT1": 0.18, "AT4": 0.08}
    },
    "관광형": {
        "CE7": {"CE7": 0.08, "FD6": 0.26, "SP7": 0.24, "CT1": 0.20, "AT4": 0.22},
        "FD6": {"CE7": 0.20, "FD6": 0.16, "SP7": 0.20, "CT1": 0.16, "AT4": 0.28},
        "SP7": {"CE7": 0.10, "FD6": 0.24, "SP7": 0.24, "CT1": 0.12, "AT4": 0.30},
        "CT1": {"CE7": 0.16, "FD6": 0.18, "SP7": 0.12, "CT1": 0.14, "AT4": 0.40},
        "AT4": {"CE7": 0.30, "FD6": 0.20, "SP7": 0.18, "CT1": 0.14, "AT4": 0.18}
    }
}

# POI 데이터 로딩
def load_poi_data():
    """POI 데이터 로딩"""
    try:
        # 배포 환경에서는 상대 경로 사용
        file_path = os.path.join(os.path.dirname(__file__), "poi_cleaned최종.csv")
        
        # 파일이 없으면 원본 경로 시도 (개발 환경)
        if not os.path.exists(file_path):
            file_path = "/Users/thain/Desktop/DS공모전/data/Training/02.라벨링데이터/TL_csv/전처리파일/poi_cleaned최종.csv"
        
        df = pd.read_csv(file_path, encoding='utf-8')
        
        poi_data = []
        for _, row in df.iterrows():
            poi = {
                'name': str(row.get('name', '')) if pd.notna(row.get('name')) else '',
                'category_group_code': str(row.get('category_group_code', 'CE7')) if pd.notna(row.get('category_group_code')) else 'CE7',
                'category_name': str(row.get('category_name', '')) if pd.notna(row.get('category_name')) else '',
                'activity_id': int(row.get('activity_id', 0)) if pd.notna(row.get('activity_id')) else 0,
                'activity_name': str(row.get('activity_name', '')) if pd.notna(row.get('activity_name')) else '',
                'lng': float(row.get('lng', 127.4)) if pd.notna(row.get('lng')) else 127.4,
                'lat': float(row.get('lat', 36.3)) if pd.notna(row.get('lat')) else 36.3,
                'address': str(row.get('address', '')) if pd.notna(row.get('address')) else '',
                'phone': str(row.get('phone', '')) if pd.notna(row.get('phone')) else '',
                'place_url': str(row.get('place_url', '')) if pd.notna(row.get('place_url')) else '',
                'naver_rating': float(row.get('naver_rating', 0)) if pd.notna(row.get('naver_rating')) else 0.0,
                'naver_review_visitor': float(row.get('naver_review_visitor', 0)) if pd.notna(row.get('naver_review_visitor')) else 0.0,
                'naver_review_blog': float(row.get('naver_review_blog', 0)) if pd.notna(row.get('naver_review_blog')) else 0.0,
                'naver_place_url': str(row.get('naver_place_url', '')) if pd.notna(row.get('naver_place_url')) else ''
            }
            poi_data.append(poi)
        
        return poi_data
    except Exception as e:
        print(f"POI 데이터 로딩 오류: {e}")
        return []

# 핵심 계산 함수들
def calculate_distance(lng1: float, lat1: float, lng2: float, lat2: float) -> float:
    """하버사인 공식으로 두 좌표 간 거리 계산 (km)"""
    R = 6371.0
    
    lat1_rad = math.radians(lat1)
    lng1_rad = math.radians(lng1)
    lat2_rad = math.radians(lat2)
    lng2_rad = math.radians(lng2)
    
    dlat = lat2_rad - lat1_rad
    dlng = lng2_rad - lng1_rad
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlng/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

def calculate_travel_time(distance_km: float, transport_style: str) -> int:
    if distance_km <= 0:
        return 0
    
    speed = TRANSPORT_SPEED.get(transport_style, 25)
    time_hours = distance_km / speed
    time_minutes = int(time_hours * 60)
    
    if transport_style == "도보형":
        return max(5, min(30, time_minutes))
    elif transport_style == "대중교통형":
        return max(5, min(60, time_minutes))
    else:
        return max(5, min(45, time_minutes))

def calculate_stay_time(category: str, pace: str, poi: Dict = None) -> int:
    """체류시간 계산 (분)"""
    base_time = BASE_STAY_TIME.get(category, 90)
    
    if poi and poi.get('category_name', '').startswith('음식점 > 간식'):
        base_time = int(base_time * 0.6)
    
    multiplier = PACE_MULTIPLIERS.get(pace, 1.0)
    return int(base_time * multiplier)

def calculate_quality_score(poi: Dict) -> float:
    """POI 품질 점수 계산"""
    rating = poi.get('naver_rating', 0)
    
    if rating == 0:
        rating = 3.5
    
    visitor_reviews = poi.get('naver_review_visitor', 0) 
    blog_reviews = poi.get('naver_review_blog', 0)
    total_reviews = visitor_reviews + blog_reviews
    
    if total_reviews < 20 or visitor_reviews == 0:
        return 0.0
    
    def rating_curve(rating):
        normalized_rating = max(1.0, min(5.0, rating))
        return ((normalized_rating - 1.0) ** 3) / 64.0
    
    def review_curve(count):
        if count <= 20:
            return 0.3
        else:
            return min(1.0, 0.3 + 0.7 * math.log(count / 20) / math.log(25))
    
    rating_score = rating_curve(rating)
    visitor_score = review_curve(visitor_reviews)
    blog_score = review_curve(blog_reviews) * 0.6
    
    final_score = (rating_score * 0.6 + 
                   visitor_score * 0.3 + 
                   blog_score * 0.1)
    
    return min(1.0, final_score)

def filter_quality_pois(poi_list: List[Dict]) -> List[Dict]:
    """품질 기준을 통과한 POI만 필터링"""
    quality_pois = []
    
    for poi in poi_list:
        quality_score = calculate_quality_score(poi)
        if quality_score > 0:
            poi['quality_score'] = quality_score
            quality_pois.append(poi)
    
    return quality_pois

# 페르소나 기반 POI 선택 시스템
def select_next_category_by_transition(current_category: str, persona_percentages: Dict, exclude_accommodation: bool = False) -> str:
    """혼합 페르소나에서 전이확률 기반 다음 카테고리 선택"""
    categories = ["CE7", "FD6", "SP7", "CT1", "AT4"]
    
    if not exclude_accommodation:
        categories.append("AD5")
    
    mixed_probabilities = {}
    
    for target_category in categories:
        mixed_prob = 0
        for persona, percentage in persona_percentages.items():
            if persona in TRANSITION_MATRICES and current_category in TRANSITION_MATRICES[persona]:
                prob = TRANSITION_MATRICES[persona][current_category].get(target_category, 0)
                mixed_prob += prob * (percentage / 100)
        mixed_probabilities[target_category] = mixed_prob
    
    weights = list(mixed_probabilities.values())
    
    if sum(weights) == 0:
        return random.choice(categories)
    
    return random.choices(categories, weights=weights)[0]

def select_start_poi_by_persona(poi_list: List[Dict], persona_percentages: Dict) -> Optional[Dict]:
    """페르소나 기반 시작점 선택"""
    global global_visited_pois
    
    if not poi_list:
        return None
    
    unvisited_pois = [poi for poi in poi_list if poi.get('name', '') not in global_visited_pois]
    
    if not unvisited_pois:
        return None
    
    quality_filtered = filter_quality_pois(unvisited_pois)
    
    if not quality_filtered:
        fallback_pois = []
        for poi in unvisited_pois:
            rating = poi.get('naver_rating', 0)
            total_reviews = poi.get('naver_review_visitor', 0) + poi.get('naver_review_blog', 0)
            if rating >= 3.0 and total_reviews >= 5:
                poi['quality_score'] = 0.3
                fallback_pois.append(poi)
        quality_filtered = fallback_pois[:10] if fallback_pois else unvisited_pois[:5]
    
    category_weights = {
        "CE7": 0, "FD6": 0, "SP7": 0, "CT1": 0, "AT4": 0
    }
    
    for persona, percentage in persona_percentages.items():
        if persona == "맛집형":
            category_weights["FD6"] += percentage * 0.5  
            category_weights["CE7"] += percentage * 0.3  
            category_weights["AT4"] += percentage * 0.2  
        elif persona == "쇼핑형":
            category_weights["SP7"] += percentage * 0.5  
            category_weights["FD6"] += percentage * 0.3  
            category_weights["CE7"] += percentage * 0.2  
        elif persona == "관광형":
            category_weights["AT4"] += percentage * 0.5  
            category_weights["CT1"] += percentage * 0.3  
            category_weights["CE7"] += percentage * 0.2  
        elif persona == "경유형":
            category_weights["FD6"] += percentage * 0.4  
            category_weights["SP7"] += percentage * 0.3  
            category_weights["CE7"] += percentage * 0.3  
    
    poi_scores = []
    for poi in quality_filtered:
        category = poi.get('category_group_code', 'CE7')
        category_score = category_weights.get(category, 0) / 100  
        quality_score = poi.get('quality_score', 0.5)
        
        final_score = quality_score * 0.8 + category_score * 0.2
        
        if final_score > 0.1:
            poi_scores.append((poi, final_score))
    
    if not poi_scores:
        selected_poi = quality_filtered[0] if quality_filtered else None
    else:
        poi_scores.sort(key=lambda x: x[1], reverse=True)
        top_candidates = poi_scores[:max(1, len(poi_scores) // 10)]
        
        pois = [item[0] for item in top_candidates]
        weights = [item[1] for item in top_candidates]
        
        selected_poi = random.choices(pois, weights=weights)[0]
    
    if selected_poi:
        global_visited_pois.add(selected_poi.get('name', ''))
    
    return selected_poi

def select_next_poi_with_constraints(current_poi: Dict, target_category: str, poi_data: List[Dict], 
                                          user_profile: Dict, local_visited_pois: set = None) -> Optional[Dict]:
    """제약조건을 적용한 다음 POI 선택"""
    global global_visited_pois
    
    if local_visited_pois is None:
        local_visited_pois = set()
    
    all_visited = global_visited_pois.union(local_visited_pois)
    
    category_pois = [
        poi for poi in poi_data 
        if poi.get('category_group_code') == target_category
        and poi.get('name', '') not in all_visited
    ]
    
    if not category_pois:
        return None
    
    quality_filtered = filter_quality_pois(category_pois)
    
    if not quality_filtered:
        fallback_pois = []
        for poi in category_pois:
            rating = poi.get('naver_rating', 0)
            total_reviews = poi.get('naver_review_visitor', 0) + poi.get('naver_review_blog', 0)
            if rating >= 3.0 and total_reviews >= 5:
                poi['quality_score'] = 0.3
                fallback_pois.append(poi)
        quality_filtered = fallback_pois
    
    if not quality_filtered:
        return None
    
    candidate_pois = []
    transport_style = user_profile.get("transport_style", "대중교통형")

    for poi in quality_filtered:
        distance = calculate_distance(
            current_poi.get('lng', 127.4), current_poi.get('lat', 36.3),
            poi.get('lng', 127.4), poi.get('lat', 36.3)
        )
    
        if transport_style == "도보형" and distance > 2.0:
            continue
        elif transport_style == "대중교통형" and distance > 15.0:
            continue  
        elif transport_style == "자가용형" and distance > 30.0:
            continue
        
        travel_time = calculate_travel_time(distance, transport_style)
        
        if transport_style == "도보형":
            distance_weight = max(0.1, 1 - distance / 2.0)
        elif transport_style == "대중교통형":
            distance_weight = max(0.3, 1 - distance / 15.0)
        else:
            distance_weight = max(0.2, 1 - distance / 30.0)
        
        quality_score = poi.get('quality_score', 0.5)
        
        final_score = quality_score * 0.75 + distance_weight * 0.25
        
        if final_score > 0.1 and travel_time < 999:
            candidate_pois.append((poi, final_score))
    
    if not candidate_pois:
        return None
    
    candidate_pois.sort(key=lambda x: x[1], reverse=True)
    top_candidates = candidate_pois[:min(15, len(candidate_pois))]
    
    pois = [item[0] for item in top_candidates]
    weights = [item[1] for item in top_candidates]
    
    selected_poi = random.choices(pois, weights=weights)[0]
    
    global_visited_pois.add(selected_poi.get('name', ''))
    
    return selected_poi

def filter_pois_by_radius(poi_data: List[Dict], hub_info: Dict) -> List[Dict]:
    """교통 허브 반경 내 POI 필터링"""
    filtered_pois = []
    hub_lng, hub_lat = hub_info["lng"], hub_info["lat"]
    max_radius = hub_info["radius_km"]
    
    for poi in poi_data:
        distance = calculate_distance(
            poi.get('lng', 127.4), poi.get('lat', 36.3),
            hub_lng, hub_lat
        )
        
        if distance <= max_radius:
            poi['distance_from_hub'] = distance
            filtered_pois.append(poi)
    
    return filtered_pois

# 동선 생성 시스템
def generate_transit_itinerary(user_profile: Dict, poi_data: List[Dict]) -> Dict:
    """경유형 특화 동선 생성"""
    
    transit_district = user_profile["transit_district"]
    time_budget = user_profile["available_time_hours"] * 60
    
    hub_info = TRANSPORT_HUBS[transit_district]
    radius_filtered = filter_pois_by_radius(poi_data, hub_info)
    
    if not radius_filtered:
        return {
            "type": "경유형 맞춤 동선",
            "error": f"{transit_district} 반경 {hub_info['radius_km']}km 내 POI 없음",
            "route": []
        }
    
    starting_poi = select_start_poi_by_persona(radius_filtered, user_profile["persona_percentages"])
    
    if not starting_poi:
        return {
            "type": "경유형 맞춤 동선", 
            "error": f"{transit_district}에서 적절한 시작점을 찾을 수 없음",
            "route": []
        }
    
    pace_multiplier = PACE_MULTIPLIERS.get(user_profile.get("travel_pace", "기본형"), 1.0)
    transit_multiplier = 0.8 * pace_multiplier
    
    route = []
    current_poi = starting_poi
    current_time = 0
    visited_pois = set()
    last_category_count = 0
    last_category = None
    
    stay_time = calculate_stay_time(starting_poi.get('category_group_code', 'CE7'), "기본형", starting_poi)
    stay_time = int(stay_time * transit_multiplier)
    
    route.append({
        "poi": starting_poi,
        "stay_duration": stay_time,
        "selection_reason": f"시작점 ({transit_district}, 경유형)",
        "type": "start"
    })
    
    current_time = stay_time
    visited_pois.add(starting_poi.get('name', ''))
    last_category = starting_poi.get('category_group_code', 'CE7')
    last_category_count = 1
    
    while current_time < time_budget:
        next_category = select_next_category_by_transition(last_category, user_profile["persona_percentages"])
        
        if last_category == next_category:
            last_category_count += 1
            if last_category_count >= 3:
                available_categories = ["CE7", "FD6", "SP7", "CT1", "AT4"]
                available_categories.remove(last_category)
                next_category = random.choice(available_categories)
                last_category_count = 1
        else:
            last_category_count = 1
        
        next_poi = select_next_poi_with_constraints(
            current_poi, next_category, radius_filtered, user_profile, visited_pois
        )
        
        if not next_poi:
            break
        
        travel_time = calculate_travel_time(
            calculate_distance(
                current_poi.get('lng', 127.4), current_poi.get('lat', 36.3),
                next_poi.get('lng', 127.4), next_poi.get('lat', 36.3)
            ),
            user_profile.get("transport_style", "대중교통형")
        )
        
        stay_time = calculate_stay_time(next_poi.get('category_group_code', 'CE7'), "기본형")
        stay_time = int(stay_time * transit_multiplier)
        
        if current_time + travel_time + stay_time > time_budget:
            break
        
        current_time += travel_time
        route.append({
            "poi": next_poi,
            "relative_time": f"+{travel_time}분 이동 → {stay_time}분 체류",
            "travel_time": travel_time,
            "stay_duration": stay_time,
            "selection_reason": f"전이확률+제약조건 ({last_category} → {next_category})"
        })
        
        current_time += stay_time
        current_poi = next_poi
        visited_pois.add(next_poi.get('name', ''))
        last_category = next_category
    
    return {
        "type": "경유형 맞춤 동선",
        "transit_district": transit_district,
        "hub_info": hub_info,
        "total_time": current_time,
        "route": route
    }

def generate_regular_itinerary(user_profile: Dict, poi_data: List[Dict]) -> Dict:
    """일반형 5개 구별 동선 생성"""
    
    travel_duration = user_profile.get("travel_duration", "당일치기")
    
    if travel_duration in TIME_BUDGETS:
        daily_budgets = TIME_BUDGETS[travel_duration]
    else:
        daily_budgets = {"1일차": 420}
    
    district_names = ["중구", "서구", "유성구", "동구", "대덕구"]
    five_routes = {}
    
    for i, district in enumerate(district_names, 1):
        district_route = generate_district_route(
            district, user_profile, poi_data, daily_budgets
        )
        five_routes[f"동선{i}({district}시작)"] = district_route
    
    return {
        "type": f"{travel_duration} 5개 구별 맞춤 동선",
        "transport_style": user_profile.get("transport_style", "대중교통형"),
        "travel_pace": user_profile.get("travel_pace", "기본형"),
        "persona_mix": user_profile.get("persona_percentages", {}),
        "routes": five_routes
    }

def generate_district_route(start_district: str, user_profile: Dict, poi_data: List[Dict], daily_budgets: Dict) -> Dict:
    """특정 구에서 시작하는 다일 동선 생성"""
    
    district_pois = []
    for poi in poi_data:
        address = poi.get('address', '')
        if isinstance(address, str) and start_district in address:
            district_pois.append(poi)
    
    starting_poi = select_start_poi_by_persona(district_pois, user_profile["persona_percentages"])
    
    if not starting_poi:
        return {
            "district": start_district,
            "error": f"{start_district}에서 시작점을 찾을 수 없습니다.",
            "itinerary": {}
        }
    
    itinerary = {}
    fixed_accommodation = None
    
    for day_num, (day, time_budget) in enumerate(daily_budgets.items(), 1):
        if day_num == 1:
            start_poi = starting_poi
            needs_accommodation = len(daily_budgets) > 1
        else:
            start_poi = fixed_accommodation if fixed_accommodation else starting_poi
            needs_accommodation = False
        
        is_last_day = (day_num == len(daily_budgets))

        daily_route = generate_single_day_route(
            user_profile, poi_data, time_budget, start_poi,
            include_accommodation=needs_accommodation,
            fixed_accommodation=fixed_accommodation,
            is_last_day=is_last_day
        )
        
        itinerary[day] = daily_route
        
        if day_num == 1 and daily_route["route"] and needs_accommodation and not is_last_day:
            last_stop = daily_route["route"][-1]
            if last_stop.get("type") == "accommodation":
                fixed_accommodation = last_stop["poi"]
    
    return {
        "district": start_district,
        "itinerary": itinerary
    }

def generate_single_day_route(user_profile: Dict, poi_data: List[Dict], time_budget_minutes: int, 
                            start_poi: Optional[Dict] = None, include_accommodation: bool = False,
                            fixed_accommodation: Optional[Dict] = None, is_last_day: bool = False) -> Dict:
    """단일 일차 동선 생성"""
    
    route = []
    current_time = 0
    visited_pois = set()
    last_category_count = 0
    last_category = None
    
    required_categories = {"FD6": False, "CE7": False}
    
    accommodation_time = 30 if include_accommodation else 0
    max_time_budget = int(time_budget_minutes * 1.2)
    min_target_time = int(time_budget_minutes * 0.8)
    
    if is_last_day:
        poi_data = [poi for poi in poi_data if poi.get('category_group_code') != 'AD5']

    effective_budget = max_time_budget - accommodation_time
    
    if start_poi:
        current_poi = start_poi
        pace = user_profile.get("travel_pace", "기본형")
    
        if start_poi.get('category_group_code') == 'AD5':
            stay_time = 0
            route.append({
                "poi": current_poi,
                "stay_duration": stay_time,
                "selection_reason": "숙소 출발점",
                "type": "accommodation_start"
            })
        else:
            stay_time = calculate_stay_time(start_poi.get('category_group_code', 'CE7'), pace, start_poi)
            route.append({
                "poi": current_poi,
                "stay_duration": stay_time,
                "selection_reason": "시작점",
                "type": "start"
            })
            
            start_category = start_poi.get('category_group_code')
            if start_category in required_categories:
                required_categories[start_category] = True
    
        current_time = stay_time
        visited_pois.add(current_poi.get('name', ''))
        last_category = current_poi.get('category_group_code', 'CE7')
        last_category_count = 1
    else:
        return {"total_time": 0, "route": []}
    
    consecutive_failures = 0
    while current_time < effective_budget and consecutive_failures < 10:
        next_category = None
        force_required = False
        
        if current_time > effective_budget * 0.7:
            missing_required = [cat for cat, visited in required_categories.items() if not visited]
            if missing_required:
                next_category = random.choice(missing_required)
                force_required = True
        
        if not next_category:
            next_category = select_next_category_by_transition(last_category, user_profile["persona_percentages"], exclude_accommodation=is_last_day)
        
        if not force_required:
            if last_category == next_category:
                last_category_count += 1
                if last_category_count >= 3:
                    available_categories = ["CE7", "FD6", "SP7", "CT1", "AT4"]
                    available_categories.remove(last_category)
                    next_category = random.choice(available_categories)
                    last_category_count = 1
            else:
                last_category_count = 1
        
        next_poi = select_next_poi_with_constraints(
            current_poi, next_category, poi_data, user_profile, visited_pois
        )
        
        attempt_count = 0
        while not next_poi and attempt_count < 5:
            if force_required:
                missing_required = [cat for cat, visited in required_categories.items() if not visited]
                if missing_required and next_category in missing_required:
                    missing_required.remove(next_category)
                if missing_required:
                    next_category = missing_required[0]
                else:
                    force_required = False
                    available_categories = ["CE7", "FD6", "SP7", "CT1", "AT4"]
                    next_category = random.choice(available_categories)
            else:
                available_categories = ["CE7", "FD6", "SP7", "CT1", "AT4"]
                if last_category in available_categories:
                    available_categories.remove(last_category)
                next_category = random.choice(available_categories)
            
            next_poi = select_next_poi_with_constraints(
                current_poi, next_category, poi_data, user_profile, visited_pois
            )
            attempt_count += 1
        
        if not next_poi:
            consecutive_failures += 1
            continue
        
        travel_time = calculate_travel_time(
            calculate_distance(
                current_poi.get('lng', 127.4), current_poi.get('lat', 36.3),
                next_poi.get('lng', 127.4), next_poi.get('lat', 36.3)
            ),
            user_profile.get("transport_style", "대중교통형")
        )
        
        stay_time = calculate_stay_time(
            next_poi.get('category_group_code', 'CE7'),
            user_profile.get("travel_pace", "기본형"),
            next_poi
        )
        
        projected_time = current_time + travel_time + stay_time
        
        if force_required:
            if projected_time > time_budget_minutes * 1.4:
                break
        else:
            if current_time < min_target_time:
                if projected_time > time_budget_minutes * 1.3:
                    break
            else:
                if projected_time > effective_budget:
                    break
        
        current_time += travel_time
        
        selection_reason = f"전이확률+제약조건 ({last_category} → {next_category})"
        if force_required:
            selection_reason = f"필수카테고리 ({next_category}) 보정"
        
        route.append({
            "poi": next_poi,
            "relative_time": f"+{travel_time}분 이동 → {stay_time}분 체류",
            "travel_time": travel_time,
            "stay_duration": stay_time,
            "selection_reason": selection_reason
        })
        
        current_time += stay_time
        current_poi = next_poi
        visited_pois.add(next_poi.get('name', ''))
        last_category = next_category
        
        if next_category in required_categories:
            required_categories[next_category] = True
        
        consecutive_failures = 0
    
    if include_accommodation and not is_last_day:
        accommodation_pois = [poi for poi in poi_data if poi.get('category_group_code') == 'AD5']
        if accommodation_pois:
            accommodation = select_next_poi_with_constraints(
                current_poi, 'AD5', poi_data, user_profile, visited_pois
            )
            if accommodation:
                travel_time_to_accommodation = calculate_travel_time(
                    calculate_distance(
                        current_poi.get('lng', 127.4), current_poi.get('lat', 36.3),
                        accommodation.get('lng', 127.4), accommodation.get('lat', 36.3)
                    ),
                    user_profile.get("transport_style", "대중교통형")
                )
                
                route.append({
                    "poi": accommodation,
                    "travel_time": travel_time_to_accommodation,
                    "stay_duration": 600,
                    "relative_time": f"+{travel_time_to_accommodation}분 이동 → 숙박",
                    "selection_reason": "숙박시설",
                    "type": "accommodation"
                })
                current_time += travel_time_to_accommodation + accommodation_time
    
    if fixed_accommodation and route and not is_last_day:
        last_poi = route[-1]['poi']
        return_time = calculate_travel_time(
            calculate_distance(
                last_poi.get('lng', 127.4), last_poi.get('lat', 36.3),
                fixed_accommodation.get('lng', 127.4), fixed_accommodation.get('lat', 36.3)
            ),
            user_profile.get("transport_style", "대중교통형")
        )
        
        route.append({
            "poi": fixed_accommodation,
            "travel_time": return_time,
            "stay_duration": 0,
            "relative_time": f"+{return_time}분 이동 → 숙소 복귀",
            "selection_reason": "숙소 복귀",
            "type": "return_to_accommodation"
        })
        
        current_time += return_time
    
    achieved_required = sum(required_categories.values())
    total_required = len(required_categories)
    
    return {
        "total_time": current_time,
        "route": route,
        "time_budget": time_budget_minutes,
        "budget_utilization": (current_time / time_budget_minutes) * 100 if time_budget_minutes > 0 else 0,
        "required_categories_achieved": f"{achieved_required}/{total_required}",
        "missing_categories": [cat for cat, visited in required_categories.items() if not visited]
    }

def generate_travel_itinerary(user_profile: Dict, poi_data: List[Dict]) -> Dict:
    """사용자 프로필 기반 여행 동선 생성"""
    
    try:
        reset_global_visited_pois()
        
        # 기본값 설정
        travel_type = user_profile.get("travel_type", "regular")
        
        if travel_type == "transit":
            return generate_transit_itinerary(user_profile, poi_data)
        else:
            return generate_regular_itinerary(user_profile, poi_data)
            
    except Exception as e:
        print(f"동선 생성 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "type": "오류 발생",
            "error": f"동선 생성 중 오류가 발생했습니다: {str(e)}",
            "route": []
        }

# Flask API 라우트
@app.route('/')
def serve_index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

@app.route('/api/recommend', methods=['POST'])
def get_recommendation():
    try:
        data = request.json
        user_profile = data.get('user_profile', {})
        
        print(f"받은 사용자 프로필: {user_profile}")  # 디버그 로그
        
        # POI 데이터 로드
        poi_data = load_poi_data()
        if not poi_data:
            return jsonify({'error': 'POI 데이터를 불러올 수 없습니다.'}), 500
        
        print(f"POI 데이터 로드 완료: {len(poi_data)}개")  # 디버그 로그
        
        # 동선 생성
        recommendation = generate_travel_itinerary(user_profile, poi_data)
        
        print(f"추천 결과: {recommendation}")  # 디버그 로그
        
        return jsonify({
            'success': True,
            'recommendation': recommendation
        })
        
    except Exception as e:
        print(f"오류 발생: {str(e)}")  # 디버그 로그
        import traceback
        traceback.print_exc()  # 상세 오류 출력
        return jsonify({'error': str(e)}), 500

@app.route('/api/test', methods=['GET'])
def test_api():
    return jsonify({'message': 'API 서버가 정상적으로 동작합니다!'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5002))
    print(f"\n🚀 대전 여행 추천 서버 시작!")
    print(f"📱 접속: http://localhost:{port}")
    app.run(debug=True, host='0.0.0.0', port=port)
