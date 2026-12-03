from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import analytics, ips, pilots

app = FastAPI(
    title="GIFT IP LAB API",
    description="카카오 선물하기 IP x 식품 콜라보 의사결정 플랫폼 백엔드 API (4-Stage MD Workflow)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ips.router)
app.include_router(analytics.router)
app.include_router(pilots.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "gift-ip-lab-api"}
