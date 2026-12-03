import sys
from pathlib import Path

# Allow running pytest from repo root or backend/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.analytics_engine import (
    calculate_demand_scores,
    calculate_food_fit,
    calculate_purchase_power_and_quadrant,
    evaluate_pilot_campaign,
    evaluate_weekly_momentum,
    simulate_campaign_gmv,
)


def test_quadrant_distinguishes_hidden_gem_vs_buzz_bubble():
    # 숨은 알짜: 몰티즈 앤 리트리버 (인지도 68 < 80, 높은 전환율 & 선물비중)
    hidden_gem = calculate_purchase_power_and_quadrant(
        awareness_score=68,
        avg_cvr=0.073,
        aov_krw=29500,
        repurchase_rate=0.32,
        gift_share=0.82,
    )
    assert hidden_gem["quadrant_class"] == "숨은 알짜 (Hidden Gem)"
    assert hidden_gem["purchase_power_idx"] >= 70.0

    # 화제성 거품: SNS 밈 IP (인지도 91 >= 80, 낮은 전환율 & 낮은 선물비중)
    bubble = calculate_purchase_power_and_quadrant(
        awareness_score=91,
        avg_cvr=0.024,
        aov_krw=17800,
        repurchase_rate=0.11,
        gift_share=0.38,
    )
    assert bubble["quadrant_class"] == "화제성 거품 (Buzz Bubble)"
    assert bubble["purchase_power_idx"] < 70.0


def test_food_fit_weighted_score_and_grade():
    res = calculate_food_fit(95, 96, 92, 94)
    assert res["weighted_fit_score"] == 94.4
    assert res["fit_grade"] == "S (최적)"

    low = calculate_food_fit(45, 50, 52, 60)
    assert low["fit_grade"] == "C (부적합)"


def test_weekly_momentum_flags():
    up = evaluate_weekly_momentum(50, 56)  # +12%
    assert up["momentum_flag"] == "급상승"

    down = evaluate_weekly_momentum(100, 90)  # -10%
    assert down["momentum_flag"] == "하락주의"

    stable = evaluate_weekly_momentum(80, 82)  # +2.5%
    assert stable["momentum_flag"] == "안정"


def test_gmv_simulator_matches_excel_logic():
    # IP007 (마루는 강쥐) 기준: 400,000 노출, CTR 7.1%, CVR 7.6%, AOV 30,800, 부스트 1.10 / 1.05
    sim = simulate_campaign_gmv(
        impressions=400000,
        base_ctr=0.071,
        base_cvr=0.076,
        aov_krw=30800,
        ctr_boost=1.10,
        cvr_boost=1.05,
    )
    assert sim["est_clicks"] == 31240
    assert sim["est_orders"] == 2493
    assert sim["est_gmv_krw"] == 76784400


def test_pilot_auto_decision_rules():
    scale_up = evaluate_pilot_campaign("종료-확대검토", 120_000_000, 620_000, 44_640, 4_520, 139_800_000)
    assert scale_up["auto_decision"] == "정규 확대(Scale-Up)"

    drop = evaluate_pilot_campaign("종료-보류", 90_000_000, 710_000, 53_250, 1_280, 22_400_000)
    assert drop["auto_decision"] == "협업 보류(Drop)"

    pending = evaluate_pilot_campaign("기획중", 50_000_000, 0, 0, 0, 0)
    assert pending["auto_decision"] == "대기"


def test_demand_scores_normalization():
    sample = [
        {"ip_id": "A", "buzz_score": 100, "search_vol_30d": 500000, "sns_mentions_30d": 50000, "community_sentiment": 1.0},
        {"ip_id": "B", "buzz_score": 50, "search_vol_30d": 250000, "sns_mentions_30d": 25000, "community_sentiment": 0.5},
    ]
    out = calculate_demand_scores(sample)
    assert out[0]["demand_composite_score"] == 100.0
    assert out[1]["demand_composite_score"] == 50.0
