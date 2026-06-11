# UML — 배치 다이어그램 (Deployment Diagram)

> **대상**: Moodia 시스템의 물리 노드·런타임 환경·통신 채널·아티팩트 배치
> **표기**: 텍스트(ASCII) — `╔══╗` 노드(서버/디바이스), `[ ]` 컴포넌트, `<<>>` 스테레오타입, `─[port]─` 통신 채널
> **출처**: `D_backend-agent/api/`, `A_kg-agent/triplestore/`, `B_ml-kg-support-agent/`, `C_frontend-agent/moodia_app/`

---

## 1. 전체 배치 다이어그램 (개발/시연 환경)

```
╔════════════════════════════════════╗
║    <<device>> Mobile / Emulator    ║         ╔═══════════════════════════════════════════╗
║    Android 14 / iOS 17             ║         ║      <<device>> Workstation (개발자 PC)    ║
║    1080×2340                       ║         ║      Ubuntu 24.04 LTS, RTX A6000 (48 GB)   ║
║┌──────────────────────────────────┐║         ║                                           ║
║│ <<artifact>> moodia_app.apk      │║         ║ ╔═══════════════════════════════════════╗ ║
║│ (Flutter 3.x release build)      │║         ║ ║ <<execution env>> uvicorn (Python3.11)║ ║
║│┌────────────────────────────────┐│║         ║ ║┌─────────────────────────────────────┐║ ║
║││ <<component>> MoodiaApp        ││║         ║ ║│ <<component>> FastAPI Backend (D)   │║ ║
║││  ─ go_router                   ││║         ║ ║│  ─ AuthRouter   ─ SearchRouter      │║ ║
║││  ─ Dio + AuthInterceptor       ││║         ║ ║│  ─ ExploreRouter ─ SongsRouter      │║ ║
║││  ─ flutter_secure_storage      ││║─HTTPS──▶║ ║│  ─ JwtService    ─ SparqlClient     │║ ║
║││  ─ graphview                   ││║  :8000  ║ ║│  ─ HashService (bcrypt cost=12)     │║ ║
║│└────────────────────────────────┘│║ JWT     ║ ║└─────────────┬─────────────┬─────────┘║ ║
║└──────────────────────────────────┘║ Bearer  ║ ╚═══════════════│═════════════│═════════╝ ║
╚════════════════════════════════════╝         ║         ┌───────┘             │           ║
                                                ║         │ HTTP                │ TCP       ║
                                                ║         │ :3030               │ :6379     ║
                                                ║ ╔═══════▼═══════════╗  ╔══════▼═════════╗ ║
                                                ║ ║ <<exec env>>      ║  ║ <<exec env>>   ║ ║
                                                ║ ║ Apache Jena       ║  ║ Redis 7.x      ║ ║
                                                ║ ║   Fuseki 4.10     ║  ║                ║ ║
                                                ║ ║┌─────────────────┐║  ║┌──────────────┐║ ║
                                                ║ ║│ <<component>>   │║  ║│ <<component>>│║ ║
                                                ║ ║│ Triplestore (A) │║  ║│ Cache (D)    │║ ║
                                                ║ ║│ /moodia/sparql  │║  ║│ TTL 300s     │║ ║
                                                ║ ║│ /moodia/data    │║  ║│ search:*     │║ ║
                                                ║ ║│ /moodia/update  │║  ║│ autocomplete:│║ ║
                                                ║ ║└─────────────────┘║  ║│ fail:<email> │║ ║
                                                ║ ║┌─────────────────┐║  ║└──────────────┘║ ║
                                                ║ ║│ <<artifact>>    │║  ╚════════════════╝ ║
                                                ║ ║│ moodia_v2.ttl   │║                     ║
                                                ║ ║│ auto_tagged_v0  │║  ╔════════════════╗ ║
                                                ║ ║│   .ttl          │║  ║ <<exec env>>   ║ ║
                                                ║ ║│ TDB2 store      │║  ║ PostgreSQL 16  ║ ║
                                                ║ ║└─────────────────┘║  ║┌──────────────┐║ ║
                                                ║ ╚═══════════════════╝  ║│ <<component>>│║ ║
                                                ║                         ║│ users·       │║ ║
                                                ║                         ║│ playlists·   │║ ║
                                                ║                         ║│ favorites    │║ ║
                                                ║                         ║└──────────────┘║ ║
                                                ║                         ╚════════════════╝ ║
                                                ║  ┌────────────────────────────────────────┐║
                                                ║  │ HTTP :3030 (POST /moodia/data?default) │║
                                                ║  │ from B 스크립트                          │║
                                                ║  └─────────────▲──────────────────────────┘║
                                                ║                │                            ║
                                                ║ ╔══════════════│═══════════════════════════╗║
                                                ║ ║ <<exec env>> │ Python 3.11 + PyTorch    ║║
                                                ║ ║              │ + transformers           ║║
                                                ║ ║┌─────────────┴─────────────────────────┐║║
                                                ║ ║│ <<component>> ML Inference (B)        │║║
                                                ║ ║│ ─ 5 PLM Ensemble                      │║║
                                                ║ ║│   • klue/roberta-large                │║║
                                                ║ ║│   • monologg/koelectra-base-v3        │║║
                                                ║ ║│   • beomi/kcbert-large                │║║
                                                ║ ║│   • klue/bert-base                    │║║
                                                ║ ║│   • lighthouse/mdeberta-v3-base       │║║
                                                ║ ║│ ─ ThemeClassifier                     │║║
                                                ║ ║│ ─ TripleBuilder                       │║║
                                                ║ ║│┌─────────────────────────────────────┐│║║
                                                ║ ║││ <<artifact>> auto_tagged_v0.ttl     ││║║
                                                ║ ║││ <<artifact>> ensemble_results.csv   ││║║
                                                ║ ║│└─────────────────────────────────────┘│║║
                                                ║ ║└───────────────────────────────────────┘║║
                                                ║ ╚═══════════════════════════════════════════╝║
                                                ╚═══════════════════════════════════════════════╝
```

---

## 2. 노드 명세

| 노드 | 종류 | OS / 런타임 | 자원 | 역할 |
|---|---|---|---|---|
| Mobile / Emulator | <<device>> | Android 14 / iOS 17 | 4 GB RAM | C 프론트엔드 실행 |
| Workstation | <<device>> | Ubuntu 24.04 | 64 GB RAM, RTX A6000 48 GB | 백엔드 + KG + ML 통합 호스트 |
| uvicorn | <<execution environment>> | Python 3.11 | (호스트 자원 공유) | FastAPI 비동기 서버 |
| Apache Jena Fuseki | <<execution environment>> | OpenJDK 21, Fuseki 4.10 | 8 GB heap | SPARQL endpoint + TDB2 |
| Redis | <<execution environment>> | Redis 7.x | 1 GB | 캐시 + rate limit |
| PostgreSQL | <<execution environment>> | PostgreSQL 16 | 4 GB | users, playlists, favorites |
| Python ML | <<execution environment>> | Python 3.11 + PyTorch + transformers | RTX A6000 48 GB | 5 PLM 앙상블 |

---

## 3. 통신 채널·프로토콜

| From → To | 프로토콜 | 포트 | 인증 | 비고 |
|---|---|---|---|---|
| Flutter → FastAPI | HTTPS (개발 시 HTTP) | 8000 | JWT Bearer | go_router + Dio |
| FastAPI → Fuseki | HTTP | 3030 | (없음, 내부망) | SPARQL Query·Update |
| FastAPI → Redis | TCP (RESP) | 6379 | (없음) | GET/SET, INCR |
| FastAPI → PostgreSQL | TCP (libpq) | 5432 | password | asyncpg |
| FastAPI → ML | (현재 미연결, 4차 예정) | TBD | TBD | 사전 계산 결과만 사용 |
| B 스크립트 → Fuseki | HTTP | 3030 | (없음) | POST /moodia/data |

---

## 4. 아티팩트 매핑

| 아티팩트 | 위치(노드) | 빌드 산출 | 크기 |
|---|---|---|---|
| `moodia_app.apk` | Mobile | `flutter build apk` | ~30 MB |
| FastAPI 코드 | Workstation/uvicorn | `D_backend-agent/api/` | — |
| `moodia_v2.ttl` (T-Box + 시드) | Fuseki TDB2 | `A_kg-agent/ontology/` | ~500 KB |
| `auto_tagged_v0.ttl` | Fuseki TDB2 | `A_kg-agent/ontology/` | 2,193 트리플 |
| `seed_eda_expanded.jsonl` | Workstation | `lyric/` | 24,246 sentence |
| 5 PLM 가중치 (HF cache) | Workstation GPU | `~/.cache/huggingface/` | ~5 GB total |
| `ensemble_results/summary.csv` | Workstation | `B_ml-kg-support-agent/experiments/` | — |

---

## 5. 시나리오: 검색 요청의 물리적 경로

```
Mobile [moodia_app.apk]
   │ HTTPS GET /v1/search?q=Dawn&genre=kpop  (JWT Bearer)
   │ TLS handshake → Dio
   ▼
Workstation:8000 [uvicorn → FastAPI]
   │ AuthInterceptor (JwtService.verify)
   │ SearchRouter
   ├──▶ Workstation:6379 [Redis]    ─ cache miss
   │
   ├──▶ Workstation:3030 [Fuseki]
   │     ARQ ARQ executes Q3
   │     reads from TDB2 (~50,000 triples)
   │     returns JSON bindings
   │
   ├──▶ Workstation:6379 [Redis]    ─ SET TTL=300s
   │
   ▼
Mobile (응답 ~48.5 ms 후 카드 리스트 + graphview 미리보기)
```

---

## 6. 운영 환경 (시연 후 가상 배포)

> 현재는 모든 컴포넌트가 단일 Workstation에서 실행 (시연용). 운영 시 노드 분리 권장.

```
[Internet]
    │
    ▼
[CDN / TLS Terminator]  ──▶  [API Gateway (NGINX)]
                                       │
              ┌────────────────────────┼────────────────────────┐
              ▼                        ▼                        ▼
       [FastAPI Pod x N]       [Fuseki Server]           [Redis Cluster]
       (k8s Deployment)        (single node, TDB2)        (master+replica)
              │
              ▼
       [PostgreSQL (RDS)]
              │
              ▼
       [ML Inference Service]
       (별도 GPU 노드, 비동기 큐)
```

(이 구성은 4차 스프린트 이후 검토 예정 — 현재는 §1만 구현)

---

## 7. PlantUML 변환 예시 (참고)

```plantuml
@startuml deployment
node "Mobile" as M {
  artifact "moodia_app.apk"
}
node "Workstation" as W {
  node "uvicorn (Py3.11)" as U {
    component "FastAPI Backend"
  }
  node "Fuseki 4.10" as F {
    component "Triplestore"
    artifact "moodia_v2.ttl"
  }
  node "Redis 7" as R {
    component "Cache"
  }
  node "PostgreSQL 16" as P {
    component "users·playlists"
  }
  node "Python ML (PyTorch)" as B {
    component "5 PLM Ensemble"
  }
}
M -[#blue]-> U : HTTPS :8000 (JWT)
U --> F : HTTP :3030
U --> R : TCP :6379
U --> P : TCP :5432
B --> F : POST /moodia/data
@enduml
```

---

## 8. 비기능 요건 매핑 (Product_Backlog.pdf §3.5)

| 요건 | 배치상 보장 |
|---|---|
| 검색 95pct ≤ 1.5 s | Redis(메모리) + Fuseki TDB2 인덱스 — 단일 워크스테이션 ~48.5 ms |
| 자동완성 ≤ 300 ms | Redis hit < 5 ms, miss 시 SPARQL ~50 ms |
| 가용성 99.5% | (운영 시) k8s replica + Redis 페일오버 |
| JWT Access 15m / Refresh 7d | uvicorn JwtService 환경변수 |
| bcrypt cost ≥ 12 | HashService 기본값 12 |
| HTTPS | (운영 시) CDN/NGINX에서 TLS 종단 |
