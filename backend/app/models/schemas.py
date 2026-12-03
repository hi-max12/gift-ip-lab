from typing import List, Optional
from pydantic import BaseModel, Field


class IPMasterResponse(BaseModel):
    ip_id: str
    ip_name: str
    category: str
    target_demo: str
    awareness_index: float
    buzz_score: float
    search_vol_30d: int
    sns_mentions_30d: int
    community_sentiment: float
    demand_composite_score: float
    top_keywords: str
    md_insight: str
    status: str


class WeeklyTrendPoint(BaseModel):
    trend_id: str
    ip_id: str
    week_num: int
    week_label: str
    search_index: float
    sns_mentions: int
    wow_search_growth: float
    momentum_flag: str


class FoodFitResponse(BaseModel):
    fit_id: str
    ip_id: str
    ip_name: str
    food_category: str
    brand_affinity: float
    pkg_goods_ext: float
    gift_price_fit: float
    viral_seasonality: float
    weighted_fit_score: float
    fit_grade: str
    recommended_price_krw: int
    collab_concept_idea: str


class QuadrantPointResponse(BaseModel):
    ip_id: str
    ip_name: str
    awareness_score: float
    similar_sku_cnt: int
    avg_ctr: float
    avg_cvr: float
    aov_krw: int
    repurchase_rate: float
    gift_share: float
    purchase_power_idx: float
    quadrant_class: str
    est_gmv_at_300k_imp: int


class SimulationRequest(BaseModel):
    ip_id: str = Field(..., examples=["IP007"])
    impressions: int = Field(300000, ge=1000, le=50000000)
    ctr_boost: float = Field(1.0, ge=0.5, le=2.5, description="한정판 굿즈/배지 등에 따른 CTR 배수")
    cvr_boost: float = Field(1.0, ge=0.5, le=2.5, description="무료 선물포장/혜택 등에 따른 CVR 배수")


class SimulationResponse(BaseModel):
    ip_id: str
    ip_name: str
    impressions: int
    applied_ctr: float
    applied_cvr: float
    aov_krw: int
    est_clicks: int
    est_orders: int
    est_gmv_krw: int


class PilotCreateRequest(BaseModel):
    ip_id: str
    campaign_name: str
    food_category: str
    status: str = Field(default="기획중")
    start_date: str
    end_date: str
    target_gmv_krw: int = Field(..., ge=1000000)
    impressions: int = 0
    clicks: int = 0
    orders: int = 0
    actual_gmv_krw: int = 0
    next_action: str = ""


class PilotResponse(PilotCreateRequest):
    pilot_id: str
    ip_name: str
    actual_ctr: float
    actual_cvr: float
    achievement_rate: float
    auto_decision: str
