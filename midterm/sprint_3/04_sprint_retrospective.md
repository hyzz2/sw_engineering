# 3차 스프린트 — Sprint Retrospective (Keep / Problem / Try)

> **일자**: 2026-05-06 (Sprint Review 직후)
> **참여**: 4인(A·B·C·D) + PM, 30분
> **형식**: KPT (Keep · Problem · Try) — 1차/2차 스프린트와 동일 구조 유지
> **출처**: 4인의 `completed/*.md` + PM `status_reports/2026-05-09_status.md`

---

## ✅ Keep (계속 유지할 좋은 점)

### K1. 단일 API 계약 (`D_backend-agent/api/openapi.md`) 운영
- D가 작성한 `openapi.md` 하나를 C-D 간 단일 계약으로 채택 → 인터페이스 충돌 거의 없음
- C `api_client.dart`를 수동으로 생성하면서도 합의 비용 최소화
- **유지 이유**: 4차 스프린트에서 OpenAPI 자동 생성 도구로 자연스럽게 확장 가능

### K2. autopilot 모드로 B의 Q1~Q4 자율 실행
- "Q5→Q1→Q2→Q3→Q4" 순서로 자율 실행 → 5 PLM 평가 + 앙상블 3종 + Pseudo-labeling 1차까지 단일 작업으로 완료
- `B_ml-kg-support-agent/completed/2026-05-09_q1q2q3q4q5_execution.md` 1개 보고서로 통합
- **유지 이유**: 큰 단위 작업을 작은 단계로 쪼개고 각 단계마다 사용자 승인 받지 않아도 되는 흐름 — 시간 절약

### K3. 검증 보고서를 Verifier 별도 레인으로 분리
- A 작성 직후 Verifier 서브에이전트가 H01·M01·M02 발견 → 다음 작업에서 즉시 수정 (`moodia_v2.ttl`)
- 자기 검증(self-approval)이 아닌 독립 검증으로 품질 확보
- **유지 이유**: PM의 `executor` 다음 `verifier` 호출 패턴이 사실상 표준화됨

### K4. KG 트리플 Pipe로 B → A 자동 태깅 인계
- B의 5 PLM 앙상블 결과 → `auto_tagged_to_triples.py` → A의 `auto_tagged_v0.ttl` (2,193 트리플)
- 사용자 개입 없이 ML → KG 자동 적재
- **유지 이유**: 학술 발표용 "ML+KG 통합" 핵심 데모

### K5. 한국어 status report
- "중간 보고해" 단축어 1번이면 표·시각화·마일스톤 포함 보고서 즉시 생성
- 사용자 의사결정 시간 단축
- **유지 이유**: 사용자 명시 선호

---

## ⚠️ Problem (개선이 필요한 문제점)

### P1. Q4 Pseudo-labeling 도메인 편향 (기쁨 92.5%)
- `lyric/` 폴더에 가사 외 텍스트(영화 리뷰, 트윗, 제품 리뷰) 혼입 → 무작위 sampling 시 "가사 도메인" 보장 불가
- AI Hub 감성 대화 학습 모델 → 가사 도메인 적용 시 confidence 분포가 다수 클래스(기쁨)로 쏠림
- **영향**: 데이터 확장 1차 결과 사용 불가
- **근본 원인**: 데이터 출처 검증 단계 누락

### P2. Linux desktop 빌드 toolchain 부재
- clang/ninja/gtk3 미설치, sudo 권한 보류 → Flutter desktop 빌드 불가
- 현재 Web/Android만 빌드 가능
- **영향**: 실기기 데모 시 desktop 옵션 사용 못함

### P3. 인스턴스 데이터가 가상 (실데이터 0건)
- 한국 가요 15곡 모두 가상 (LunaQ, NovaK 등 알파벳 코드명) — 저작권 회피 목적
- 멜론 크롤링 데이터(2019~2023) 확보됐으나 KG에 적재 안 됨
- **영향**: 학술 발표 시 "실제 한국 가요 KG"라 주장 불가능
- **근본 원인**: A-3-1 Melon 크롤링 안정화 작업 미완 → A-3-2 적재 단계로 진행 어려움

### P4. SHACL 제약·KG Embedding·LLM→SPARQL 모두 미구현
- KG_노래검색_택소노미.pdf §3 P1 L01(자연어→SPARQL) 누락 → P1 충족률 14건 중 13건 (93%)
- SHACL 제약(BPM > 0, ms:releasedDate xsd:date 등) 없어 잘못된 트리플 거절 안 함
- KG Embedding(TransE) 미적용 → P3 RC2 충족 0%
- **영향**: 학술 평가 점수 B+ (A 미달)
- **근본 원인**: 3차 스프린트 SP 우선순위에서 LLM 통합이 P2로 밀림

### P5. 검색 결과의 LyricSentence ↔ Song 미연결
- 365 LyricSentence 인스턴스가 적재됐지만 어떤 Song에 속하는지 `ms:partOf` 같은 관계 없음
- 검색 결과에서 곡 단위로 집계 못함
- **영향**: 가사 수준 의미 검색 가치 절반만 활용

### P6. Linux 디스크 잔여 5.9 GB
- pip/HF cache 12 GB 회수 후에도 추가 모델/이미지 다운로드 시 부족 가능성
- **영향**: 4차 스프린트에서 KG Embedding 모델·Q4 보강 데이터 다운로드 시 risk

---

## 🔬 Try (다음 스프린트에 시도할 것)

### T1. 데이터 출처별 화이트리스트 도입 (P1 → 해소)
- `lyric/code/lyrics.csv`, `lyric/previous_csv/lyrics_analyzed_final.csv` 의 `sentences` 컬럼만 사용
- 라벨별 차등 임계치: 기쁨 0.95+ / 기타 0.7+
- Q3 best 앙상블(C Per-emo)로 분류기 교체
- **담당**: B / **목표**: 4차 스프린트 D2까지 보강 데이터 +5,000문장

### T2. NER 자동 mint 파이프라인 (P3 → 부분 해소)
- B의 KLUE-NER 결과 → `msd:person_*`, `msd:place_*` 자동 생성 → Fuseki INSERT
- 가상 데이터 대신 실 한국 가요 가사 NER 결과로 Person/Place 인스턴스 채우기
- **담당**: B + A / **목표**: 4차 스프린트 D5까지 50개 Person 인스턴스

### T3. LLM → SPARQL 변환기 1차 도입 (P4 → 해소)
- D 백엔드에 LangChain SPARQL 모듈 또는 자체 프롬프트 템플릿 통합
- "60년대 록 슬픈 곡" 자연어 → Q3 SPARQL 자동 변환
- **담당**: D + A / **목표**: 4차 스프린트 종료까지 5종 자연어 패턴 지원

### T4. SHACL 제약 추가 (P4 → 부분 해소)
- `ms:bpm xsd:integer >= 0`, `ms:releasedDate xsd:date`, `ms:hasMood ms:Mood (1)` 등
- `pyshacl` 또는 Jena SHACL Validator로 적재 전 검증
- **담당**: A / **목표**: 4차 스프린트 D3까지 10종 제약

### T5. Song ↔ LyricSentence 관계 추가 (P5 → 해소)
- `ms:partOf` ObjectProperty 추가 (LyricSentence → Song)
- 자동 태깅 시 source song URI 식별 → mint
- **담당**: A + B / **목표**: 4차 스프린트 D2

### T6. TDB2 영구 모드 전환
- 현재 in-memory → Fuseki 재시작 시 데이터 휘발
- TDB2 디스크 저장으로 전환 + start/stop 스크립트 갱신
- **담당**: A / **목표**: 4차 스프린트 D1

### T7. 디스크 모니터링 스크립트 (P6)
- `df -h /home`이 5 GB 이하 시 PM에 알림 (pre-commit hook 또는 daily cron)
- pip cache, HF cache 자동 회수
- **담당**: PM / **목표**: 4차 스프린트 D1

---

## 액션 아이템 (Action Items)

| # | 액션 | 담당 | 마감 | 우선 |
|---|---|:--:|---|:--:|
| AI-1 | T1 가사 전용 소스 + 차등 임계치 → Q4 보강 | B | 4차 D2 | P1 |
| AI-2 | T2 KLUE-NER → KG mint 파이프라인 | B + A | 4차 D5 | P1 |
| AI-3 | T3 LLM → SPARQL 변환기 1차 | D + A | 4차 D8 | P1 |
| AI-4 | T4 SHACL 제약 10종 | A | 4차 D3 | P2 |
| AI-5 | T5 `ms:partOf` 관계 + 자동 태깅 source 매핑 | A + B | 4차 D2 | P1 |
| AI-6 | T6 TDB2 영구 모드 + 백업 스크립트 | A | 4차 D1 | P1 |
| AI-7 | T7 디스크 모니터링 | PM | 4차 D1 | P3 |

---

## 1차/2차/3차 스프린트 회고 비교

| 항목 | 1차 (~04/07) | 2차 (~04/14) | 3차 (~05/06) |
|---|---|---|---|
| **Keep** | MT 일정 중에도 스크럼 진행 | 역할 분담 + 공동 학습 | 단일 API 계약 + autopilot + Verifier 별도 레인 |
| **Problem** | 처음 쓰는 기술·데이터 수집 시간 소요 | NER 요구사항 누락으로 우선순위 재조정 | Q4 도메인 편향 + 실데이터 부재 + LLM 미통합 |
| **Try** | Jira 도입 시도 | 요구사항 변동 사전 점검 | 화이트리스트 + LLM→SPARQL + SHACL + TDB2 |

> **회고 패턴**: 매 스프린트마다 새로운 기술 도입 시 **사전 출처/요구사항 검증** 부족 — 4차에서는 T1 화이트리스트로 명시적으로 해소 시도.
