"""
Seed JSON 파일 기반 인메모리 Repository.
실제 프로덕션 전환 시 SQLAlchemy / PostgreSQL Repository로 교체하기 쉬운 인터페이스 구조입니다.
"""
import json
from pathlib import Path
from typing import Dict, List, Optional

from app.services.analytics_engine import (
    calculate_demand_scores,
    calculate_food_fit,
    calculate_purchase_power_and_quadrant,
    evaluate_pilot_campaign,
    evaluate_weekly_momentum,
    simulate_campaign_gmv,
)

SEED_DIR = Path(__file__).resolve().parent.parent / "seed_json"


def _load_json(filename: str) -> List[Dict]:
    path = SEED_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Seed file not found: {path}. Run `python scripts/seed_from_excel.py` first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


class DataRepository:
    def __init__(self) -> None:
        self._ip_master: List[Dict] = _load_json("ip_master.json")
        self._trends: List[Dict] = _load_json("weekly_demand_trend.json")
        self._fits: List[Dict] = _load_json("food_category_fit.json")
        self._benchmarks: List[Dict] = _load_json("sales_benchmark.json")
        self._pilots: List[Dict] = _load_json("pilot_campaigns.json")
        self._ip_name_map: Dict[str, str] = {
            r["ip_id"]: r["ip_name"] for r in self._ip_master
        }

    def list_ips(self, category: Optional[str] = None) -> List[Dict]:
        scored = calculate_demand_scores(self._ip_master)
        if category:
            scored = [r for r in scored if r["category"] == category]
        return sorted(scored, key=lambda x: x["demand_composite_score"], reverse=True)

    def get_ip(self, ip_id: str) -> Optional[Dict]:
        for r in calculate_demand_scores(self._ip_master):
            if r["ip_id"] == ip_id:
                return r
        return None

    def get_weekly_trends(self, ip_id: str) -> List[Dict]:
        rows = sorted(
            [r for r in self._trends if r["ip_id"] == ip_id],
            key=lambda x: x["week_num"],
        )
        enriched = []
        for idx, row in enumerate(rows):
            prev_val = rows[idx - 1]["search_index"] if idx > 0 else 0
            mom = evaluate_weekly_momentum(prev_val, row["search_index"])
            enriched.append({**row, **mom})
        return enriched

    def get_food_fits(
        self, ip_id: Optional[str] = None, food_category: Optional[str] = None
    ) -> List[Dict]:
        rows = self._fits
        if ip_id:
            rows = [r for r in rows if r["ip_id"] == ip_id]
        if food_category:
            rows = [r for r in rows if r["food_category"] == food_category]

        enriched = []
        for r in rows:
            calc = calculate_food_fit(
                r["brand_affinity"],
                r["pkg_goods_ext"],
                r["gift_price_fit"],
                r["viral_seasonality"],
            )
            enriched.append(
                {**r, "ip_name": self._ip_name_map.get(r["ip_id"], ""), **calc}
            )
        return enriched

    def get_quadrant_data(self) -> List[Dict]:
        enriched = []
        for r in self._benchmarks:
            quad = calculate_purchase_power_and_quadrant(
                r["awareness_score"],
                r["avg_cvr"],
                r["aov_krw"],
                r["repurchase_rate"],
                r["gift_share"],
            )
            sim_300k = simulate_campaign_gmv(
                impressions=300000,
                base_ctr=r["avg_ctr"],
                base_cvr=r["avg_cvr"],
                aov_krw=r["aov_krw"],
            )
            enriched.append(
                {
                    **r,
                    "ip_name": self._ip_name_map.get(r["ip_id"], ""),
                    **quad,
                    "est_gmv_at_300k_imp": sim_300k["est_gmv_krw"],
                }
            )
        return enriched

    def get_benchmark_by_ip(self, ip_id: str) -> Optional[Dict]:
        for r in self._benchmarks:
            if r["ip_id"] == ip_id:
                return {**r, "ip_name": self._ip_name_map.get(ip_id, "")}
        return None

    def list_pilots(self, status: Optional[str] = None) -> List[Dict]:
        rows = self._pilots
        if status:
            rows = [r for r in rows if r["status"] == status]
        enriched = []
        for r in rows:
            ev = evaluate_pilot_campaign(
                r["status"],
                r["target_gmv_krw"],
                r["impressions"],
                r["clicks"],
                r["orders"],
                r["actual_gmv_krw"],
            )
            enriched.append(
                {**r, "ip_name": self._ip_name_map.get(r["ip_id"], ""), **ev}
            )
        return enriched

    def create_pilot(self, payload: Dict) -> Dict:
        next_num = len(self._pilots) + 1
        new_row = {
            "pilot_id": f"PL-2026-{next_num:02d}",
            **payload,
        }
        self._pilots.append(new_row)
        ev = evaluate_pilot_campaign(
            new_row["status"],
            new_row["target_gmv_krw"],
            new_row["impressions"],
            new_row["clicks"],
            new_row["orders"],
            new_row["actual_gmv_krw"],
        )
        return {
            **new_row,
            "ip_name": self._ip_name_map.get(new_row["ip_id"], ""),
            **ev,
        }


repo = DataRepository()
