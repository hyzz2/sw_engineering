# 3차 스프린트 계획서

> **스프린트명**: 3차 스프린트 — End-to-End 파이프라인 1차 검증
> **기간**: 2026-04-15 ~ 2026-04-21 (7일)
> **목표**: 가사 → 전처리 → KG 적재 → 검색 API → Flutter 표시 파이프라인 최초 관통
> **작성**: pm-agent / 2026-05-08

---

## 1. 스프린트 목표 (Sprint Goal)

> "60년대 록 장르 슬픈 곡"을 자연어로 검색하면 Flutter 화면에 결과가 출력되고, 그 결과를 그래프로 탐색할 수 있는 End-to-End 파이프라인 1차 검증"

구체적 달성 기준:
- Apache Jena Fuseki 인스턴스가 실제로 구동되어 SPARQL 쿼리에 응답한다.
- FastAPI `/v1/search` 엔드포인트가 Fuseki SPARQL을 호출하고 JSON을 반환한다.
- Flutter 검색 화면이 실제 API 결과를 표시한다.
- 베이스라인 감정 분류 모델의 재현 평가 수치를 확인한다.

---

## 2. 참여 인원 및 역할

| 역할 | 담당 | 주 산출물 |
|---|---|---|
| A (KG) | 최현정 | Fuseki 적재 + SPARQL 엔드포인트 가동 |
| B (ML) | 전수현 PO | 베이스라인 평가 + 자동 태깅 프로토타입 |
| C (Front) | 이정우 | 검색·자동완성 UI + api_client.dart |
| D (Back) | 최미령 | 라우터 실구현 + Redis + DB 마이그레이션 |
| PM | 전수현 | 스프린트 운영·블로커 해소·중간 점검 |

---

## 3. 백로그 항목 (Sprint Backlog)

### P1 — Must (이번 스프린트 완료 목표)

#### A (지식그래프)
| ID | 작업 | SP | 의존 |
|---|---|---|---|
| A-3-1 | 메타데이터 수집 안정화 (Melon 크롤링 재시도 로직) | 5 | — |
| A-3-2 | Fuseki 실제 적재 (샘플 20곡 이상 트리플 업로드) | 8 | A-3-1 |
| A-3-3 | SPARQL 엔드포인트 가동 + D 연동 테스트 | 5 | A-3-2, D-3-1 |
| A-3-4 | JSON ↔ RDF 변환 규칙 v1.1.0 확정 | 3 | B-3-1 |

#### B (KG 서포트 + 모델)
| ID | 작업 | SP | 의존 |
|---|---|---|---|
| B-3-1 | 베이스라인 모델 재현 평가 (KoBERT, F1 측정) | 8 | — |
| B-3-2 | 자동 태깅 프로토타입 (hasMood/Lyrics Theme 트리플 출력) | 8 | B-3-1, A-3-4 |

#### C (프론트엔드)
| ID | 작업 | SP | 의존 |
|---|---|---|---|
| C-3-1 | D openapi.md 기반 api_client.dart 실제 구현 | 5 | D-3-1 |
| C-3-2 | 검색 화면 실제 API 결과 표시 | 8 | C-3-1, D-3-2 |
| C-3-3 | 자동완성 debounce 구현 (≤300ms) | 5 | C-3-1 |

#### D (백엔드)
| ID | 작업 | SP | 의존 |
|---|---|---|---|
| D-3-1 | `/auth` 라우터 실구현 (signup/login/refresh/logout) | 8 | — |
| D-3-2 | `/search` 엔드포인트 실구현 (A SPARQL 래핑 + JSON 변환) | 8 | A-3-3 |
| D-3-3 | `/autocomplete` 실구현 (≤300ms 목표) | 5 | D-3-2 |
| D-3-4 | Redis 실제 연결 + TTL 5분 캐시 적용 | 5 | — |
| D-3-5 | PostgreSQL DB 모델 + Alembic 마이그레이션 | 5 | — |

### P2 — Should (여유 시 완료)

| ID | 담당 | 작업 | SP |
|---|---|---|---|
| B-3-3 | B | 데이터 확장 1차 +1000문장 (AI Hub 라벨 매핑) | 8 |
| C-3-4 | C | graphview POC — song_detail 화면 그래프 렌더링 | 5 |
| C-3-5 | C | 하단 보관함(Like) 탭 화면 | 3 |
| A-3-5 | A | MusicBrainz ETL 파이프라인 1차 | 8 |

---

## 4. 협업 마일스톤

| 날짜 | 마일스톤 | 참여 |
|---|---|---|
| 2026-04-15 | JSON 데이터 포맷 최종 확정·공유 | A + B + D + PM |
| 2026-04-17 | SPARQL 엔드포인트 + FastAPI 연동 확인 | A + D |
| 2026-04-18 | api_client.dart 1차 완성 + 검색 화면 API 연결 | C + D |
| 2026-04-20 | RDF 변환 → Fuseki 적재 → Flutter 표시 End-to-End 1차 검증 | A + B + C + D |
| 2026-04-21 | Sprint Review + Retrospective | 전체 |

---

## 5. Sprint Review 데모 시나리오 (줄거리)

**주제**: "Moodia로 60년대 록 장르 슬픈 곡 찾기"

1. **D (백엔드)**: 로그인 후 JWT 발급 과정 터미널/Swagger로 시연
2. **A (KG)**: SPARQL Workbench에서 `Q3 - 록 장르 슬픈 곡` 샘플 쿼리 직접 실행
3. **C (프론트)**: Flutter 앱에서 "60년대 록 슬픈" 검색 → 결과 리스트 표시
4. **C + A**: 곡 상세 화면에서 그래프 탐색 POC (graphview)
5. **B (ML)**: 베이스라인 감정 분류 F1 수치 발표 + 자동 태깅 출력 샘플

---

## 6. Definition of Done (완료 기준)

- [ ] Fuseki 구동 확인 (`/moodia/ping` 200 OK)
- [ ] `/v1/search?q=록+슬픔` 호출 시 결과 JSON 반환
- [ ] Flutter 검색 화면에 실제 API 결과 1건 이상 표시
- [ ] 베이스라인 F1 수치 문서화 (`B_ml-kg-support-agent/experiments/`)
- [ ] 모든 P1 작업 `completed/*.md` 보고서 작성

---

## 7. 리스크 & 대응

| 리스크 | 확률 | 영향 | 대응 |
|---|---|---|---|
| Fuseki 적재 실패 (데이터 형식 오류) | 중 | 높음 | A-3-4(변환 규칙) 먼저 완료 후 A-3-2 진행 |
| API 응답 지연 (>1.5s) | 낮 | 중간 | Redis 캐시 우선 적용 (D-3-4) |
| 모델 F1 재현 안 됨 | 중 | 중간 | 원본 학습 환경 재구성, B가 PM에 블로커 즉시 공지 |
| C-D 인터페이스 불일치 | 중 | 높음 | 2026-04-15 JSON 포맷 합의 마일스톤 준수 |
