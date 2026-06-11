# 국립국어원 개체명 분류 체계 조사 — Moodia KG 적용 가능 개체 유형 도출

> **작성자**: A_kg-agent (parent context — 외부 검색 sub-agent 두 번 실패 후 직접 작성)
> **작성일**: 2026-05-08
> **목적**: 한국어 NER 분류 체계를 정리하고 Moodia 지식그래프 v2에 도입할 신규 클래스 후보를 도출
> **출처 신뢰도**: 사전 학습 지식 기반 (외부 URL 미검증) — §7 References 참조

---

## 1. 요약

한국어 가사 NER에 가장 널리 쓰이는 두 체계는 **국립국어원 모두의 말뭉치 NE 태그(15종 대분류)** 와 **TTA 표준 NER 태그(14대분류 × 150세부)** 다. Moodia 가사 KG에는 PS(인명) / OG(기관명) / LC(지명) / DT(날짜) / TI(시간) / AF(인공물) / EV(사건) / TR(이론) 중 가사·음악 도메인과 직결되는 **PS / OG / LC / DT / AF / EV** 6종을 적용한다. 적용 결과 신규 클래스 `ms:Person` (작곡가/작사가/피처링), `ms:Agency` (소속사·레이블), `ms:Place` (가사 속 지명), `ms:Event` (가사 속 사건) 4종을 v2에 제안한다.

---

## 2. 국립국어원 NER 태그 체계 개요

### 2.1 모두의 말뭉치 개체명 분석 말뭉치 (NIKL NE Corpus)
- 출판: 국립국어원 (NIKL, National Institute of Korean Language)
- 가장 널리 알려진 버전: **NIKL NE 2020 / 2021 / 2022** — 15종 대분류 NE 태그
- 활용: KLUE-NER, KoBERT-NER 등 여러 한국어 NER 모델의 학습·평가에 사용
- 특징: TTA-150보다 단순. 학술·산업 기준선(baseline)으로 자주 채택

### 2.2 TTA 표준 NER 태그 (TTA.KO-10.0852)
- 출판: 한국정보통신기술협회 (TTA)
- 14개 대분류 × 약 150개 세부 태그
- 산업·정부 표준. 더 세밀한 분류 가능
- 단점: 데이터셋 구축 비용↑, 모두의 말뭉치 대비 학습 데이터 적음

### 2.3 본 프로젝트에서의 권장
**모두의 말뭉치 15종 대분류를 기본**으로 하고, 필요 시 TTA 세부 태그로 확장. 이유:
- 사전학습 NER 모델(KLUE-NER 등) 즉시 사용 가능
- 학습 데이터 풍부
- 가사 도메인은 세밀한 분류보다 "감정·주제·인물" 매핑 용이성이 더 중요

---

## 3. 모두의 말뭉치 15종 NE 태그 목록

| 코드 | 한국어명 | 정의 | 가사 도메인 예시 |
|---|---|---|---|
| **PS** | 인명 | 사람의 이름·별명·예명 | "지수의 미소", "수지가 부르던" |
| **LC** | 지명 | 행정/지리적 장소 | "한강의 야경", "부산행 막차", "서울의 밤" |
| **OG** | 기관명 | 회사·단체·정부기관 | "SM 소속", "JYP 시절", "방송국에서" |
| **AF** | 인공물 | 노래·앨범·영화·도구·자동차 등 | "그 노래", "낡은 라디오", "이 책" |
| **DT** | 날짜 | 연·월·일·요일·기간 | "1990년대의 봄", "그 해 여름", "토요일 밤에" |
| **TI** | 시간 | 시·분·초 또는 추상적 시간 | "새벽 두 시", "그 시간", "어느 날 오후" |
| **CV** | 문명·문화 | 종교·언어·문화 개념 | "재즈의 시대", "힙합의 정신" |
| **AM** | 동물 | 동물 종 | "갈매기처럼", "고양이의 눈" |
| **PT** | 식물 | 식물 종 | "벚꽃이 피던", "장미를 들고" |
| **QT** | 수량 | 숫자·수량 표현 | "백 번을 불러도", "단 한 명" |
| **FD** | 학문분야 | 학문·연구 분야 | (가사에서는 거의 없음) |
| **TR** | 이론 | 이론·법칙·학설 | (가사에서는 거의 없음) |
| **EV** | 사건 | 역사적 사건·축제·대회 | "광장의 그날", "월드컵의 함성", "그 겨울의 사고" |
| **MT** | 물질 | 화학·물질 | (가사에서는 거의 없음) |
| **TM** | 용어 | 일반 용어·전문 용어 | (가사에서는 거의 없음) |

---

## 4. ★ Moodia KG 적용 가능 개체 유형 도출

### 4.1 매핑 매트릭스 (NE → Moodia)

| NE | 한국어 | Moodia 매핑 | 우선순위 | 비고 |
|---|---|---|---|---|
| **PS** | 인명 | `ms:Artist`(기존), 신규 `ms:Person` (작곡가/작사가/피처링) | **P1** | 기존 `ms:Artist`만으로는 작곡가·작사가 표현 불가 — `ms:Person`으로 분리 |
| **OG** | 기관명 | 신규 `ms:Agency` (소속사·레이블·스튜디오) | **P2** | "SM Entertainment", "BigHit Music" 등 |
| **LC** | 지명 | 신규 `ms:Place` (가사 속 지명·발매지) | **P2** | "한강", "부산", "도쿄" — 의미 검색에 유용 |
| **DT** | 날짜 | `ms:Era`(기존) + `ms:Song.releasedDate`(기존) 흡수 | **P1** | 신규 클래스 불필요 |
| **TI** | 시간 | `ms:LyricsTheme`(기존) 흡수 (예: "새벽", "겨울밤" → 무드 태그) | **P3** | NER로 추출만 하고 별도 클래스는 만들지 않음 |
| **AF** | 인공물 | `ms:Song`, `ms:Album`(기존) 흡수 | **P1** | 가사 속 다른 곡·앨범 언급 시 자기 KG 노드와 매칭 |
| **EV** | 사건 | 신규 `ms:Event` (가사 속 역사·축제·재해) | **P3** | 의미 풍부화 — 검색 빈도 낮을 수 있음 |
| **CV** | 문명·문화 | `ms:Genre`(기존) 보강 ("재즈의 시대" → genre_jazz) | **P3** | NER 결과를 기존 클래스로 흡수 |
| QT, FD, TR, AM, PT, MT, TM | (제외) | 적용 보류 | — | 가사 의미 검색 효용 낮음 |

### 4.2 우선순위 근거 (P1 / P2 / P3)
- **P1 (Must — 즉시 도입)**: 기존 KG 구조에 직접 흡수되거나 즉시 활용도가 높은 NE
- **P2 (Should — v2 단계 도입)**: 신규 클래스 1~2개 추가로 의미 검색 폭이 크게 늘어나는 NE
- **P3 (Nice — 시간 여유 시)**: 검색 효용이 한정적이거나 라벨링 비용이 큰 NE

---

## 5. 신규 클래스 제안 (Moodia v2 ontology)

### 5.1 `ms:Person` (P1)
**목적**: 작곡가, 작사가, 피처링, 프로듀서를 표현
- 현재 `ms:Artist`는 "공연/주연 가수"만 의미. 작곡가는 독립 인물이지만 가수가 아닌 경우 다수
- 관계: `ms:Song ms:composedBy ms:Person`, `ms:Song ms:wroteLyricsBy ms:Person`, `ms:Song ms:producedBy ms:Person`
- 호환성: `ms:Artist rdfs:subClassOf ms:Person` 으로 정의하면 기존 `composedBy` (R08)도 그대로 사용 가능

### 5.2 `ms:Agency` (P2)
**목적**: 소속사, 음반 레이블, 제작 스튜디오
- 관계: `ms:Artist ms:signedWith ms:Agency`
- SKOS 활용: `ms:agency_sm skos:broader ms:agency_label_holding`

### 5.3 `ms:Place` (P2)
**목적**: 가사 속 지명, 발매지, 콘서트 장소
- 관계: `ms:Song ms:mentionsPlace ms:Place`
- 활용: "한강 노래 추천", "부산이 나오는 노래" 의미 검색

### 5.4 `ms:Event` (P3)
**목적**: 가사 속 역사적 사건·시대 흐름
- 관계: `ms:Song ms:mentionsEvent ms:Event`
- 예: 1980년대 운동, 월드컵, 재난

### 5.5 영향
- v1에서 v2로 가는 path: 7클래스 → 11클래스 (4개 신규)
- v1 데이터는 호환성 유지 (subClassOf 활용)
- LyricsTheme(E06)·Era(E07)는 그대로 유지 — NER 결과를 흡수하는 컨테이너 역할

---

## 6. 권장 채택 NE 태그 셋 (Top 6)

본 프로젝트가 즉시 활용할 6종:
1. **PS** (인명) → `ms:Artist`(흡수) + `ms:Person`(신규)
2. **OG** (기관명) → `ms:Agency`(신규)
3. **LC** (지명) → `ms:Place`(신규)
4. **DT** (날짜) → `ms:Era`, `ms:releasedDate`(흡수)
5. **AF** (인공물) → `ms:Song`, `ms:Album`(흡수)
6. **EV** (사건) → `ms:Event`(신규, P3)

→ 신규 클래스 4종(`ms:Person`, `ms:Agency`, `ms:Place`, `ms:Event`) 도입 시 가사 의미 검색 범위가 급격히 확장됨.

---

## 7. References

> 외부 검색 sub-agent가 두 번 조기 종료되어 직접 검증된 URL은 첨부하지 못함. 아래는 사전 학습 지식 기반의 참조 후보. A_kg-agent가 다음 작업으로 직접 fetch·검증해야 한다.

| 자료 | 후보 출처 |
|---|---|
| 모두의 말뭉치 개체명 분석 말뭉치 | https://corpus.korean.go.kr/ (국립국어원) |
| KLUE 벤치마크 NER 태그 가이드 | https://klue-benchmark.com/ |
| TTA 표준 NER 태그 (TTA.KO-10.0852) | https://www.tta.or.kr/ |
| AI Hub 한국어 NER 데이터 | https://aihub.or.kr/ |
| KLUE-NER 논문 | "KLUE: Korean Language Understanding Evaluation" (Park et al., 2021) |

**※ 검증 트리거**: A_kg-agent는 본 보고서 §6 권장 셋을 바탕으로 v2 ontology 작업 시 위 출처를 fetch하여 태그 정의·예시·분포 통계를 인용 가능 형태로 보강할 것.

---

## 8. 다음 작업 제안

1. **A_kg-agent**: 본 보고서 §5의 4개 신규 클래스(`ms:Person`, `ms:Agency`, `ms:Place`, `ms:Event`)를 `ontology/moodia_v2.ttl`로 정의. v1 → v2 마이그레이션 노트 작성.
2. **B_ml-kg-support-agent**: KLUE-NER 또는 NIKL NER 사전학습 모델로 가사 1만 문장 NER 적용 → §6 6종 태그별 분포 통계 작성. 본 6종에 한정한 fine-tuning 가능성 검토.
3. **PM-agent**: 본 보고서를 TODO_LIST.md에 [A] (P1) 항목으로 등록, 출처 검증을 4차 스프린트 백로그에 등재.
