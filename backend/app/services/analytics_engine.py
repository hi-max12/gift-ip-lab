"""
GIFT IP LAB 핵심 4단계 분석 엔진
data/gift_ip_lab_mock_data.xlsx 의 수식과 1:1 동일하게 설계되었습니다.
"""
from typing import Dict, List


# ==============================================================================
# 가중치 및 비즈니스 임계값 설정 (기획/MD 정책 변경 시 이 영역만 수정)
# ==============================================================================
DEMAND_WEIGHTS = {
    "buzz": 0.35,
    "search_norm": 0.25,
    "sns_norm": 0.20,
    "sentiment": 0.20,
}

FIT_WEIGHTS = {
    "brand_affinity": 0.30,      # IP-식품 세계관 어울림
    "pkg_goods_ext": 0.30,       # 패키지·굿즈 확장성
    "gift_price_fit": 0.25,      # 선물하기 적정 가격대 (2~3만원대)
    "viral_seasonality": 0.15,   # 바이럴·시즌 기획 적합도
}

PURCHASE_POWER_BENCHMARKS = {
    "cvr_ref": 0.08,         # 전환율 8% 기준 (40점)
    "aov_ref": 35000,        # 객단가 35,000원 기준 (20점)
    "repurchase_ref": 0.45,  # 재구매율 45% 기준 (20점)
    "gift_share_ref": 0.85,  # 선물 구매 비중 85% 기준 (20점)
}

QUADRANT_THRESHOLDS = {
    "awareness_x": 80.0,       # 대중 인지도 기준선
    "purchase_power_y": 70.0,  # 실제 구매전환력 기준선
}


# ==============================================================================
# Stage 1: 고객 수요 파악 (Demand Composite & Momentum)
# ==============================================================================
def calculate_demand_scores(ip_rows: List[Dict]) -> List[Dict]:
    """
    전체 IP 풀 내에서 검색량/SNS 언급량을 상대 정규화(Max Scaling)한 뒤
    버즈 점수 및 커뮤니티 긍정률과 가중합하여 수요 종합점수(0~100)를 산출합니다.
    """
    if not ip_rows:
        return []

    max_search = max(r["search_vol_30d"] for r in ip_rows) or 1
    max_sns = max(r["sns_mentions_30d"] for r in ip_rows) or 1

    results = []
    for r in ip_rows:
        search_norm = (r["search_vol_30d"] / max_search) * 100.0
        sns_norm = (r["sns_mentions_30d"] / max_sns) * 100.0
        sentiment_score = r["community_sentiment"] * 100.0

        composite = (
            r["buzz_score"] * DEMAND_WEIGHTS["buzz"]
            + search_norm * DEMAND_WEIGHTS["search_norm"]
            + sns_norm * DEMAND_WEIGHTS["sns_norm"]
            + sentiment_score * DEMAND_WEIGHTS["sentiment"]
        )
        results.append({**r, "demand_composite_score": round(composite, 1)})
    return results


def evaluate_weekly_momentum(prev_search_idx: float, curr_search_idx: float) -> Dict:
    """전주 대비 검색량 증감률(WoW) 계산 및 모멘텀 플래그 판별"""
    if prev_search_idx <= 0:
        return {"wow_search_growth": 0.0, "momentum_flag": "안정"}

    wow = (curr_search_idx - prev_search_idx) / prev_search_idx
    if wow >= 0.08:
        flag = "급상승"
    elif wow <= -0.05:
        flag = "하락주의"
    else:
        flag = "안정"
    return {"wow_search_growth": round(wow, 4), "momentum_flag": flag}


# ==============================================================================
# Stage 2: 상품과의 적합성 분석 (IP x Food Category Fit)
# ==============================================================================
def calculate_food_fit(
    brand_affinity: float,
    pkg_goods_ext: float,
    gift_price_fit: float,
    viral_seasonality: float,
) -> Dict:
    """식품 카테고리별 4대 지표 가중평균 및 등급(S/A/B/C) 반환"""
    score = (
        brand_affinity * FIT_WEIGHTS["brand_affinity"]
        + pkg_goods_ext * FIT_WEIGHTS["pkg_goods_ext"]
        + gift_price_fit * FIT_WEIGHTS["gift_price_fit"]
        + viral_seasonality * FIT_WEIGHTS["viral_seasonality"]
    )
    score = round(score, 1)

    if score >= 90:
        grade = "S (최적)"
    elif score >= 80:
        grade = "A (우수)"
    elif score >= 70:
        grade = "B (보통)"
    else:
        grade = "C (부적합)"

    return {"weighted_fit_score": score, "fit_grade": grade}


# ==============================================================================
# Stage 3: 매출 가능성 검증 (4사분면 분류 & GMV 시뮬레이터)
# ==============================================================================
def calculate_purchase_power_and_quadrant(
    awareness_score: float,
    avg_cvr: float,
    aov_krw: float,
    repurchase_rate: float,
    gift_share: float,
) -> Dict:
    """
    인지도(X축)와 실제 구매전환력(Y축)을 비교하여
    '화제성 거품 IP'와 '숨은 알짜 IP'를 자동으로 분리합니다.
    """
    b = PURCHASE_POWER_BENCHMARKS
    raw_power = (
        (avg_cvr / b["cvr_ref"]) * 40.0
        + (aov_krw / b["aov_ref"]) * 20.0
        + (repurchase_rate / b["repurchase_ref"]) * 20.0
        + (gift_share / b["gift_share_ref"]) * 20.0
    )
    purchase_power_idx = round(min(100.0, raw_power), 1)

    high_x = awareness_score >= QUADRANT_THRESHOLDS["awareness_x"]
    high_y = purchase_power_idx >= QUADRANT_THRESHOLDS["purchase_power_y"]

    if high_x and high_y:
        quadrant = "핵심 투자 (Star)"
    elif not high_x and high_y:
        quadrant = "숨은 알짜 (Hidden Gem)"
    elif high_x and not high_y:
        quadrant = "화제성 거품 (Buzz Bubble)"
    else:
        quadrant = "관망 (Watch)"

    return {
        "purchase_power_idx": purchase_power_idx,
        "quadrant_class": quadrant,
    }


def simulate_campaign_gmv(
    impressions: int,
    base_ctr: float,
    base_cvr: float,
    aov_krw: int,
    ctr_boost: float = 1.0,
    cvr_boost: float = 1.0,
) -> Dict:
    """노출수 및 프로모션 부스트 계수에 따른 예상 클릭/주문/GMV 시뮬레이션"""
    applied_ctr = base_ctr * ctr_boost
    applied_cvr = base_cvr * cvr_boost
    est_clicks = round(impressions * applied_ctr)
    est_orders = round(est_clicks * applied_cvr)
    est_gmv = round(est_orders * aov_krw)
    return {
        "applied_ctr": round(applied_ctr, 4),
        "applied_cvr": round(applied_cvr, 4),
        "est_clicks": est_clicks,
        "est_orders": est_orders,
        "est_gmv_krw": est_gmv,
    }


# ==============================================================================
# Stage 4: 소규모 파일럿 성과 추적 & Go/No-Go 자동 판정
# ==============================================================================
def evaluate_pilot_campaign(
    status: str,
    target_gmv_krw: int,
    impressions: int,
    clicks: int,
    orders: int,
    actual_gmv_krw: int,
) -> Dict:
    """파일럿 퍼널 지표(CTR, CVR, 목표 달성률) 산출 및 차기 액션 자동 판정"""
    actual_ctr = (clicks / impressions) if impressions > 0 else 0.0
    actual_cvr = (orders / clicks) if clicks > 0 else 0.0
    achievement_rate = (actual_gmv_krw / target_gmv_krw) if target_gmv_krw > 0 else 0.0

    if status == "기획중":
        decision = "대기"
    elif achievement_rate >= 1.0 and actual_cvr >= 0.05:
        decision = "정규 확대(Scale-Up)"
    elif achievement_rate >= 0.7:
        decision = "최적화 유지(Iterate)"
    else:
        decision = "협업 보류(Drop)"

    return {
        "actual_ctr": round(actual_ctr, 4),
        "actual_cvr": round(actual_cvr, 4),
        "achievement_rate": round(achievement_rate, 4),
        "auto_decision": decision,
    }
