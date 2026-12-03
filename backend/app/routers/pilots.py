from typing import List, Optional
from fastapi import APIRouter, HTTPException

from app.models.schemas import PilotCreateRequest, PilotResponse
from app.services.repository import repo

router = APIRouter(prefix="/api/v1/pilots", tags=["Stage 4: Small-Scale Pilot Tracker"])


@router.get("", response_model=List[PilotResponse])
def get_pilots(status: Optional[str] = None):
    return repo.list_pilots(status=status)


@router.post("", response_model=PilotResponse, status_code=201)
def create_pilot(req: PilotCreateRequest):
    if not repo.get_ip(req.ip_id):
        raise HTTPException(status_code=404, detail=f"Unknown ip_id: {req.ip_id}")
    return repo.create_pilot(req.model_dump())
