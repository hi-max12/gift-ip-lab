# GIFT IP LAB — 카카오 선물하기 IP × 식품 콜라보 의사결정 플랫폼

> **핵심 문제의식**: *"IP의 화제성을 확인하는 데서 끝나는 것이 아니라, 고객의 선호를 상품 적합성과 구매 데이터로 검증해 실제 판매 기회로 연결한다."*

**GIFT IP LAB**은 2030 타깃 IP의 검색·SNS 트렌드 파악부터 식품 카테고리 적합성 평가, 인지도 대비 실제 구매전환력(화제성 거품 vs 숨은 알짜) 판별, 소규모 파일럿 성과 추적까지 MD의 4단계 의사결정 워크플로우를 데이터와 코드로 구현한 프로젝트입니다.

---

## 프로젝트 구조

```text
gift-ip-lab/
├── README.md                          # 프로젝트 소개 및 실행 가이드
├── data/
│   └── gift_ip_lab_mock_data.xlsx     # 개발자 전달용 7-Sheet Mock DB & 수식 모델
├── scripts/
│   └── seed_from_excel.py             # Excel -> backend/app/seed_json/*.json 변환기
├── backend/
│   ├── requirements.txt               # FastAPI, Pydantic, Pandas, Pytest
│   ├── app/
│   │   ├── main.py                    # FastAPI 애플리케이션 엔트리포인트
│   │   ├── models/schemas.py          # REST API 요청/응답 스키마
│   │   ├── services/
│   │   │   ├── analytics_engine.py    # 4단계 스코어링·4사분면·GMV 시뮬레이터 핵심 로직
│   │   │   └── repository.py          # Seed JSON 기반 Repository 레이어
│   │   ├── routers/                   # ips.py, analytics.py, pilots.py
│   │   └── seed_json/                 # Excel에서 추출된 5개 정규화 JSON 테이블
│   └── tests/
│       └── test_analytics_engine.py   # Excel 수식과 백엔드 로직 일치 여부 단위 테스트
└── frontend/
    └── index.html                     # 단독 실행·GitHub Pages 배포 가능한 인터랙티브 대시보드
```

---

## 4단계 MD 분석 로직 요약

| 단계 | 핵심 질문 | 주요 지표 및 계산 로직 (`analytics_engine.py`) |
| :--- | :--- | :--- |
| **① 고객 수요 파악** | 지금 2030이 반응하는 IP는? | `수요 종합점수 = 버즈(35%) + 검색량 정규화(25%) + SNS 정규화(20%) + 긍정률(20%)`<br>전주 대비 검색지수 증감률(WoW) `+8%↑ 급상승 / -5%↓ 하락주의` |
| **② 상품 적합성 분석** | 어떤 식품군·굿즈와 어울리는가? | `가중 적합도 = 세계관 어울림(30%) + 패키지·굿즈 확장성(30%) + 선물가격대(25%) + 바이럴(15%)`<br>`S(90↑) / A(80↑) / B(70↑) / C` 등급 자동 부여 |
| **③ 매출 가능성 검증** | 인기만 높은 거품 IP는 아닌가? | `구매전환력(Y) = CVR(40) + 객단가(20) + 재구매율(20) + 선물비중(20)`<br>`인지도(X≥80)` × `구매력(Y≥70)` 기준 **핵심 투자 / 숨은 알짜 / 화제성 거품 / 관망** 4사분면 분류 + GMV 시뮬레이터 |
| **④ 소규모 파일럿 트래커** | 테스트 후 확대할까 보류할까? | 퍼널(노출→클릭→주문→GMV) 기반 목표 달성률 산출<br>`달성률 ≥ 100% AND CVR ≥ 5%` → **정규 확대(Scale-Up)**, `70% 미만` → **협업 보류(Drop)** |

---

## 빠른 실행 방법 (Quick Start)

### 1. 프론트엔드 데모 바로 보기 (설치 불필요)
`frontend/index.html` 파일을 브라우저로 바로 열거나, GitHub Repository Settings → **Pages**에서 배포하면 즉시 인터랙티브 데모를 시연할 수 있습니다.

### 2. 엑셀 데이터 수정 후 JSON 시드 재생성
`data/gift_ip_lab_mock_data.xlsx`를 수정한 뒤 아래 명령어로 백엔드 시드 데이터를 갱신합니다.
```bash
pip install -r backend/requirements.txt
python scripts/seed_from_excel.py
```

### 3. 백엔드 API 서버 실행 (FastAPI + Swagger UI)
```bash
cd backend
uvicorn app.main:app --reload
```
서버 실행 후 `http://127.0.0.1:8000/docs` 에서 모든 API 엔드포인트를 테스트할 수 있습니다.
- `GET /api/v1/ips` : 수요 종합점수 순 IP 목록
- `GET /api/v1/ips/{ip_id}/trends` : 6주 검색·SNS 시계열 & 모멘텀 플래그
- `GET /api/v1/ips/{ip_id}/fit` : 식품 4개 카테고리별 가중 적합도 및 협업 기획안
- `GET /api/v1/analytics/quadrant` : 인지도 vs 구매전환력 4사분면 데이터
- `POST /api/v1/analytics/simulate` : 노출수·부스트 계수 기반 예상 GMV 시뮬레이션
- `GET / POST /api/v1/pilots` : 소규모 파일럿 트래커 조회 및 신규 등록

### 4. 단위 테스트 실행
```bash
pytest backend/tests/test_analytics_engine.py -v
```
