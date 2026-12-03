from typing import List, Optional
from fastapi import APIRouter, HTTPException

from app.models.schemas import FoodFitResponse, IPMasterResponse, WeeklyTrendPoint
from app.services.repository import repo

router = APIRouter(prefix="/api/v1/ips", tags=["Stage 1 & 2: Demand & Food Fit"])


@router.get("", response_model=List[IPMasterResponse])
def get_ips(category: Optional[str] = None):
    return repo.list_ips(category=category)


@router.get("/{ip_id}", response_model=IPMasterResponse)
def get_ip_detail(ip_id: str):
    item = repo.get_ip(ip_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"IP '{ip_id}' not found")
    return item


@router.get("/{ip_id}/trends", response_model=List[WeeklyTrendPoint])
def get_ip_trends(ip_id: str):
    trends = repo.get_weekly_trends(ip_id)
    if not trends:
        raise HTTPException(status_code=404, detail=f"Trends for '{ip_id}' not found")
    return trends


@router.get("/{ip_id}/fit", response_model=List[FoodFitResponse])
def get_ip_food_fit(ip_id: str, food_category: Optional[str] = None):
    fits = repo.get_food_fits(ip_id=ip_id, food_category=food_category)
    if not fits:
        raise HTTPException(status_code=404, detail=f"Fit data for '{ip_id}' not found")
    return fits
