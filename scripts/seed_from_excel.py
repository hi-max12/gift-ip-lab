"""
Excel -> Seed JSON 변환 스크립트
data/gift_ip_lab_mock_data.xlsx 시트를 파싱하여 backend/app/seed_json/*.json 으로 내보냅니다.
"""
import json
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
EXCEL_PATH = BASE_DIR / "data" / "gift_ip_lab_mock_data.xlsx"
OUTPUT_DIR = BASE_DIR / "backend" / "app" / "seed_json"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TABLE_CONFIG = {
    "01_ip_master": {
        "header_row": 3,
        "nrows": 12,
        "out": "ip_master.json",
        "drop_cols": ["demand_composite_score"],
    },
    "02_weekly_demand_trend": {
        "header_row": 3,
        "nrows": 72,
        "out": "weekly_demand_trend.json",
        "drop_cols": ["ip_name", "wow_search_growth", "momentum_flag"],
    },
    "03_food_category_fit": {
        "header_row": 3,
        "nrows": 48,
        "out": "food_category_fit.json",
        "drop_cols": ["ip_name", "weighted_fit_score", "fit_grade"],
    },
    "04_sales_benchmark": {
        "header_row": 3,
        "nrows": 12,
        "out": "sales_benchmark.json",
        "drop_cols": ["ip_name", "purchase_power_idx", "quadrant_class", "est_gmv_at_300k_imp"],
    },
    "05_pilot_campaigns": {
        "header_row": 3,
        "nrows": 6,
        "out": "pilot_campaigns.json",
        "drop_cols": ["ip_name", "actual_ctr", "actual_cvr", "achievement_rate", "auto_decision"],
    },
}


def clean_col_name(col: str) -> str:
    """엑셀 헤더의 줄바꿈 및 '(PK)', '(FK)', '(Formula)' 보조 라벨 제거"""
    return str(col).split("\n")[0].split(" (")[0].strip()


def export_excel_to_seed_json() -> None:
    if not EXCEL_PATH.exists():
        raise FileNotFoundError(f"Excel file not found: {EXCEL_PATH}")

    for sheet_name, cfg in TABLE_CONFIG.items():
        df = pd.read_excel(
            EXCEL_PATH,
            sheet_name=sheet_name,
            header=cfg["header_row"],
            nrows=cfg["nrows"],
        )
        df.columns = [clean_col_name(c) for c in df.columns]
        # 파생 수식 컬럼은 백엔드 analytics_engine에서 동적 계산하므로 원천 컬럼만 보관
        cols_to_drop = [c for c in cfg["drop_cols"] if c in df.columns]
        df = df.drop(columns=cols_to_drop)

        records = df.to_dict(orient="records")
        out_path = OUTPUT_DIR / cfg["out"]
        out_path.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"[OK] {sheet_name:24s} -> {out_path.relative_to(BASE_DIR)} ({len(records)} rows)")


if __name__ == "__main__":
    export_excel_to_seed_json()
