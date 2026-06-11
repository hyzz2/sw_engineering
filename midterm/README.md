# Moodia 프로젝트 — 중간 발표 자료 모음 (midterm/)

> **작성일**: 2026-05-10
> **편집자**: pm-agent (4인 산출물 통합)
> **대상**: 3차 스프린트 종료 후 중간 발표
> **원본 보존**: 본 폴더의 모든 자료는 `A_/B_/C_/D_/pm-agent/` 폴더의 원본 산출물을 **읽기 전용 참조**하여 통합·요약한 결과이며, 원본 파일은 일체 수정하지 않음.

---

## 폴더 구조

```
midterm/
├── README.md                       ← 본 문서 (네비게이션)
│
├── sprint_3/                       1) 3차 스프린트 (4월 29일 ~ 5월 6일)
│   ├── 01_sprint_backlog.md        Sprint Backlog (역할별 분기, 우선순위)
│   ├── 02_scrum_meetings.md        Scrum 회의록
│   ├── 03_burndown_chart.md        소멸차트 (Burndown Chart)
│   ├── 04_sprint_retrospective.md  Sprint Retrospective (Keep/Problem/Try)
│   └── 05_next_sprint.md           Next Sprint (4차 스프린트 계획)
│
├── uml/                            UML 다이어그램
│   ├── 01_class_diagram.md         클래스 다이어그램
│   ├── 02_use_case_diagram.md      유스케이스 다이어그램
│   └── 03_sequence_diagram.md      순차 다이어그램 (검색·로그인·자동태깅)
│
├── midterm_presentation/           3) 중간 발표 자료
│   ├── 01_role_contributions.md    역할별 진행 산출물
│   └── 02_product_backlog_mapping.md  Product Backlog (P1/P2/P3) 충족도 + 산출물 매핑
│
├── architecture/                   4) 앱 프로세스 아키텍처
│   └── 01_system_architecture.md   KG 포함 시스템 아키텍처 (Flutter–FastAPI–Fuseki–ML)
│
└── knowledge_graph/                5~8) 지식그래프 산출물
    ├── 01_tbox_schema.md           T-Box (스키마: 클래스·관계·속성)
    ├── 02_abox_instances.md        A-Box (인스턴스: 한국 가요 15곡 + LyricSentence 365)
    ├── 03_kg_verification.md       KG 검증 결과 (정적·동적·E2E)
    └── 04_kg_visualization.md      KG 시각화 (그래프 다이어그램 + SPARQL 결과 그래프)
```

---

## 1. 3차 스프린트 (sprint_3/)

| 문서 | 핵심 내용 |
|---|---|
| Sprint Backlog | A/B/C/D 4역할별 P1/P2 백로그 항목, SP, 의존 관계 |
| Scrum 회의록 | 4월 29일 ~ 5월 6일 일일 스크럼 7회 요약 |
| 소멸차트 | 일자별 잔여 SP 추세 (95 SP → 9 SP) |
| Sprint Retrospective | Keep / Problem / Try 항목 정리 |
| Next Sprint | 4차 스프린트 계획 (실데이터 + LLM→SPARQL + TDB2) |

## 2. UML (uml/)

| 다이어그램 | 핵심 내용 |
|---|---|
| 클래스 다이어그램 | KG 도메인 + 백엔드 라우터 + Flutter 화면 클래스 구조 |
| 유스케이스 다이어그램 | Guest/Member/Admin 행위자 + 4가지 핵심 유스케이스 |
| 순차 다이어그램 | (a) 로그인 (b) 검색 (c) 자동 태깅 → KG 적재 |

## 3. 중간 발표 (midterm_presentation/)

| 문서 | 핵심 내용 |
|---|---|
| 역할별 산출물 | A/B/C/D 4인의 핵심 결과물·증빙 경로 |
| Product Backlog 충족도 | KG_노래검색_택소노미.pdf §3 + Product_Backlog.pdf 항목 충족 매트릭스 |

## 4. 시스템 아키텍처 (architecture/)

- Flutter (C) — FastAPI (D) — Apache Jena Fuseki (A) — ML 모델 (B) 4-tier 구조
- KG ↔ ML 자동 태깅 루프 + Redis 캐시 + JWT 인증

## 5~8. 지식그래프 (knowledge_graph/)

| 문서 | 산출물 종류 |
|---|---|
| T-Box | 클래스 11종 · ObjectProperty 15종 · DataProperty 16종 |
| A-Box | 한국 가요 15곡 + 365 LyricSentence + 자동 태깅 트리플 |
| 검증 | 정적 문법 + 라이브 SPARQL + E2E (D 백엔드 48.5ms) |
| 시각화 | ER 다이어그램 + 그래프 토폴로지 + Theme 분포 |

---

## 라이브 서비스 (참고용)

| 서비스 | URL |
|---|---|
| Apache Jena Fuseki SPARQL | http://localhost:3030/moodia/sparql |
| Moodia Flutter Web | http://localhost:8080/ |
| FastAPI Backend | http://localhost:8003/v1 (Swagger: /docs) |
