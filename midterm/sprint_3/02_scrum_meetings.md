# 3차 스프린트 — Scrum 회의록

> **기간**: 2026-04-29 ~ 2026-05-06 (8일, 일일 스크럼 7회 + 스프린트 리뷰)
> **형식**: 매일 09:30 — 15분 스탠드업 (3 질문)
> **출처**: `pm-agent/status_reports/*.md` + 4인의 `completed/*.md` 보고서 통합

---

## 일일 스크럼 3 질문 형식

1. 어제 무엇을 했는가?
2. 오늘 무엇을 할 것인가?
3. 블로커는 무엇인가?

---

## Day 1 — 2026-04-29 (화) | Sprint Planning + Day-1 Standup

### Sprint Planning (60분)
- 3차 스프린트 골 합의: "End-to-End 1차 관통"
- 28개 백로그 항목 / 145 SP 산정
- 마일스톤 6개 확정 (4/29, 5/1, 5/3, 5/4, 5/5, 5/6)

### 일일 스크럼

| 역할 | 어제 | 오늘 | 블로커 |
|---|---|---|---|
| **A** | 2차 스프린트 retrospective | moodia_v1.ttl 7클래스 8관계 정의 | 없음 |
| **B** | 시드 데이터 통계 보고 (3,436문장) | 라벨 코드 99 중립 처리 결정 | 없음 |
| **C** | 1·2차 스프린트 UI 통합 | pubspec.yaml + Riverpod 의존성 | 없음 |
| **D** | 1·2차 스프린트 JWT 설계 | api/openapi.md 작성 | A의 Fuseki URL 확정 대기 |

> **결정 사항**: B는 중립 5건을 제거하고 6-class로 진행. JSON 응답 포맷은 D `openapi.md`를 단일 계약으로 채택.

---

## Day 2 — 2026-04-30 (수)

| 역할 | 어제 | 오늘 | 블로커 |
|---|---|---|---|
| **A** | moodia_v1.ttl 작성 (253 트리플) | URI/prefix 정책 + sample_queries 8종 | 없음 |
| **B** | 6-class 변환 완료 (3,431) | EDA 증강 (koeda 0.0.4 설치) | conda env `sw_eng` PyTorch 2.5.1 검증 |
| **C** | 7화면 placeholder + go_router 라우팅 | 디자인 토큰 (라이트·다크) | 없음 |
| **D** | api/openapi.md 작성 | JWT auth 모듈 (`auth/jwt.py`) | A의 SPARQL prefix 합의 필요 |

> **결정 사항**: prefix 합의 — `ms:` = `http://music-search.org/ontology#`, `msd:` = `http://music-search.org/data/`.

---

## Day 3 — 2026-05-01 (목)

| 역할 | 어제 | 오늘 | 블로커 |
|---|---|---|---|
| **A** | URI 정책 + SPARQL 8종 작성 | Apache Jena Fuseki 5.4.0 설치 + 가동 | `/opt/apache-jena-fuseki-5.4.0/` 권한 확인 |
| **B** | EDA 증강 24,246문장 생성 | Q2 baseline 평가 시작 (klue-roberta 먼저) | GPU 메모리 49 GB 확인 |
| **C** | 라이트·다크 토큰 + theme.dart | api_client.dart Dio + interceptor placeholder | D openapi.md 최종 확정 대기 |
| **D** | jwt.py + 7 라우터 스켈레톤 | sparql_client.py 작성 | A의 라이브 엔드포인트 |

> **마일스톤 1 — SPARQL 엔드포인트 라이브**: A가 17:00 `--mem --update /moodia` 모드로 Fuseki 가동 → D `sparql_client.py` 즉시 통합 테스트 → 5초 만에 200 OK 확인.

---

## Day 4 — 2026-05-02 (금)

| 역할 | 어제 | 오늘 | 블로커 |
|---|---|---|---|
| **A** | Fuseki 가동 + sample_data_v0.ttl 적재 (400 트리플) | sample_queries 13건 실행 + 결과 검증 | 없음 |
| **B** | klue-roberta F1 0.855 (3 seeds) | 5 PLM 평가 마무리 + Q3 앙상블 시작 | 없음 |
| **C** | api_client.dart 1차 작성 | Web 빌드 (`flutter build web`) | Linux toolchain (clang/gtk3) 부재 — Web만 사용 |
| **D** | sparql_client.py + cache 데코레이터 | `/v1/search` 실구현 (Fuseki 호출 + JSON) | 없음 |

> **블로커 발생**: C — Linux desktop 빌드용 clang/ninja/gtk3 미설치, sudo 권한 보류. Web/Android 빌드만 진행하기로 결정.

---

## Day 5 — 2026-05-03 (토)

| 역할 | 어제 | 오늘 | 블로커 |
|---|---|---|---|
| **A** | sample queries 13건 결과 저장 (`run/query_results/`) | 검증 보고서 작성 + verifier H01·M01·M02 발견 | 없음 |
| **B** | Q3 3 앙상블 비교 (Uniform / Model-w / Per-emo) | best C Per-emo F1 0.861 ★ | 없음 |
| **C** | Web 빌드 36 MB 정적 host (port 8080, PID 564197) | 검색 화면 API 1차 연결 | 없음 |
| **D** | `/v1/search` 라이브 — 응답 48.5 ms | api_client.dart C에 인계 | 없음 |

> **마일스톤 3 — Flutter Web ↔ FastAPI ↔ Fuseki 1차 관통**: C 검색 화면 → D `/v1/search?q=Dawn` → A SPARQL → 응답 200 OK / 48.5 ms 확인 → **End-to-End 데모 가능**.

---

## Day 6 — 2026-05-04 (일)

| 역할 | 어제 | 오늘 | 블로커 |
|---|---|---|---|
| **A** | verifier 보고서 (H01·M01·M02) | NER 택소노미 연구 + v2 4 신규 클래스 도입 | 없음 |
| **B** | Q4 Pseudo-labeling 1차 (5,000 후보) | 1,028 통과 (20.6%) — **기쁨 92.5% 편향 발견** | lyric/ 폴더에 영화 리뷰 등 혼입 |
| **C** | 검색 화면 → 카드 리스트 렌더 | song_detail 화면 graphview POC 시작 | 없음 |
| **D** | api_client.dart 인계 완료 | `/v1/explore/{node_id}` 1-hop 라이브 | 없음 |

> **블로커 발생**: B — Q4 Pseudo-labeling 도메인 편향 발견. 가사 전용 소스로 재실행 필요 → 4차 스프린트 P1 이월.

---

## Day 7 — 2026-05-05 (월)

| 역할 | 어제 | 오늘 | 블로커 |
|---|---|---|---|
| **A** | moodia_v2.ttl 적재 (348 트리플 추가) | 한국 가요 15곡 가상 데이터 (`sample_data_v2_korean.ttl`) 작성 + 적재 (409 트리플) | 없음 |
| **B** | Q4 보강 계획 수립 | 자동 태깅 트리플 365 LyricSentence → A 인계 | 없음 |
| **C** | graphview 1-hop POC 노드 5개 렌더 | song_detail 화면 그래프 인터랙션 | 없음 |
| **D** | `/v1/explore` 1-hop / 2-hop 검증 | 캐시 데코레이터 + Redis URL placeholder | Redis 실연결 4차 이월 |

> **마일스톤 5 — 자동 태깅 트리플 KG 적재 완료**: B → A 인계 → `auto_tagged_v0.ttl` 2,193 트리플 적재 → 라이브 KG 총 **3,055 트리플** 도달.

---

## Day 8 — 2026-05-06 (화) | Sprint Review + Retrospective

### Sprint Review (45분)
- 데모 시나리오 시연:
  1. **A**: Fuseki Workbench에서 `Aurora의 모든 곡` SPARQL 직접 실행 (S1 → 2건)
  2. **D**: `curl http://localhost:8003/v1/search?q=Dawn` → 48.5 ms JSON 반환
  3. **C**: Flutter Web (8080) → 검색 화면에서 "Dawn" 입력 → 결과 카드 1건 표시
  4. **B**: 자동 태깅 결과 분포 SPARQL (`SELECT ?theme (COUNT(?s) AS ?n) ...`) → daily 264 / love 32 / ...
  5. **A**: DESCRIBE msd:song_dawn_chaser → 모든 속성 Turtle 반환

### 라이브 데모 결과 요약

| 항목 | 측정값 | 목표 (Product Backlog) | 결과 |
|---|---:|---:|:--:|
| Fuseki 트리플 수 | 3,055 | — | ✅ |
| 검색 응답 (D `/v1/search`) | 48.5 ms | 1,500 ms | ✅ 30× 빠름 |
| Flutter Web 빌드 크기 | 36 MB | — | ✅ |
| 자동 태깅 LyricSentence | 365 | — | ✅ |
| 베이스라인 best F1 | 0.861 | (재현 가능) | ✅ |

### Sprint Retrospective
> 별도 문서 `04_sprint_retrospective.md` 참고

---

## 회의 통계 요약

| 지표 | 값 |
|---|---|
| 총 회의 횟수 | 8 (planning 1 + standup 7) |
| 평균 standup 길이 | 13분 |
| Sprint Review | 45분 |
| Sprint Retrospective | 30분 |
| 발생 블로커 | 3건 (Linux toolchain / Q4 편향 / Redis 4차 이월) |
| 해소된 블로커 | 2건 (1건은 4차 이월) |
