from typing import List
from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    QuadrantPointResponse,
    SimulationRequest,
    SimulationResponse,
)
from app.services.analytics_engine import simulate_campaign_gmv
from app.services.repository import repo

router = APIRouter(prefix="/api/v1/analytics", tags=["Stage 3: Sales Potential & Simulation"])


@router.get("/quadrant", response_model=List[QuadrantPointResponse])
def get_quadrant():
    return repo.get_quadrant_data()


@router.post("/simulate", response_model=SimulationResponse)
def simulate_gmv(req: SimulationRequest):
    bench = repo.get_benchmark_by_ip(req.ip_id)
    if not bench:
        raise HTTPException(status_code=404, detail=f"Benchmark for '{req.ip_id}' not found")

    result = simulate_campaign_gmv(
        impressions=req.impressions,
        base_ctr=bench["avg_ctr"],
        base_cvr=bench["avg_cvr"],
        aov_krw=bench["aov_krw"],
        ctr_boost=req.ctr_boost,
        cvr_boost=req.cvr_boost,
    )
    return {
        "ip_id": req.ip_id,
        "ip_name": bench["ip_name"],
        "impressions": req.impressions,
        "aov_krw": bench["aov_krw"],
        **result,
    }
