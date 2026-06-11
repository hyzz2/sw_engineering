# UML — 상태 다이어그램 (State Machine Diagram)

> **대상**: Moodia 도메인 객체의 생명주기와 상태 전이
> **표기**: 텍스트(ASCII) — `(*)` 초기/종료, `[ ]` 상태, `--이벤트/액션-->` 전이
> **출처**: `D_backend-agent/api/`, `A_kg-agent/ontology/moodia_v2.ttl`, `B_ml-kg-support-agent/completed/*.md`

---

## SM-1. Song 객체 생명주기

곡(Song)이 시스템에 들어와서 KG에 적재되고, 자동 태깅을 거쳐 사용자에게 노출되기까지의 상태.

```
                          (*)
                           │ Admin: POST /v1/songs
                           ▼
                  ┌────────────────────┐
                  │      Draft         │
                  │ (메타만 입력됨)      │
                  │ entry / 입력 검증   │
                  └─────────┬──────────┘
                            │ KG INSERT 완료
                            ▼
                  ┌────────────────────┐
                  │   MetadataLoaded   │
                  │ (Fuseki에 트리플)   │
                  │ ─ title, artist,   │
                  │   genre, year      │
                  └────┬──────────┬────┘
                       │          │
                       │          │ B 자동 태깅 트리거
                       │          ▼
                       │ ┌────────────────────┐
                       │ │   AutoTagging       │
                       │ │ (B ML 처리 중)      │
                       │ │ do / 5 PLM ensemble│
                       │ │     + theme rule    │
                       │ └────┬──────────┬─────┘
                       │      │ 성공      │ 실패 (conf < 0.5)
                       │      ▼          ▼
                       │ ┌────────────┐  ┌─────────────┐
                       │ │ AutoTagged │  │ HumanReview │
                       │ │ hasMood ✓  │  │ (큐 대기)    │
                       │ │ hasTheme ✓ │  │             │
                       │ └─────┬──────┘  └──────┬──────┘
                       │       │ similarTo 계산  │ Admin 수동 태깅
                       │       ▼                │
                       │ ┌────────────────┐    │
                       │ │   Published    │◀───┘
                       │ │ (검색 가능)     │
                       │ │ entry / Redis  │
                       │ │   캐시 무효화   │
                       │ └───────┬────────┘
                       └────────►│
                                 │ Admin: DELETE
                                 ▼
                          ┌──────────────┐
                          │   Deleted    │
                          │ (트리플 삭제) │
                          └──────┬───────┘
                                 │
                                 ▼
                                (*)
```

### 1.1 상태별 KG 트리플 차이

| 상태 | 보유 트리플 | 검색 노출 |
|---|---|---|
| Draft | (없음) | ✗ |
| MetadataLoaded | a Song, title, performedBy, hasGenre | ✓ (검색은 됨) |
| AutoTagging | (전이 중, 수정 불가) | ✓ |
| AutoTagged | + hasMood, hasLyricsTheme, taggingConfidence | ✓ |
| Published | + similarTo (양방향), hasEra | ✓ (모든 쿼리 적합) |
| HumanReview | AutoTagged 동일 + needsReview 플래그 | ✓ (관리자만) |
| Deleted | (모든 트리플 DROP) | ✗ |

---

## SM-2. JWT 토큰 생명주기

```
                    (*)
                     │ POST /v1/auth/login 성공
                     ▼
            ┌──────────────────┐
            │      Issued      │
            │ Access TTL=15m   │
            │ Refresh TTL=7d   │
            │ entry / save to  │
            │   secure_storage │
            └────────┬─────────┘
                     │ 첫 API 요청
                     ▼
            ┌──────────────────┐
            │      Active      │◀──────────────┐
            │ (정상 사용 중)    │                │
            │ JWT verify OK    │                │
            └─┬───────┬────────┘                │
              │       │                          │ POST /v1/auth/refresh
              │       │                          │ (새 페어 발급)
              │       │ exp - now ≤ 60s         │
              │       ▼                          │
              │  ┌────────────────┐              │
              │  │ ExpiringSoon   │──tick exp────┤
              │  │ (Flutter 자동  │              │
              │  │   refresh 감지)│              │
              │  └────────┬───────┘              │
              │           │ 자동 refresh         │
              │           └──────────────────────┘
              │
              │ exp 도달 (재발급 안 됨)
              ▼
            ┌──────────────────┐
            │     Expired      │
            │ 401 Unauthorized │
            │ entry / clear    │
            │   access only    │
            └────────┬─────────┘
                     │ Refresh 살아있음 → 재발급
                     ▼  (Active로 복귀)
                     │
                     │ Refresh 도 만료 / 사용자 logout / refresh 5회 거부
                     ▼
            ┌──────────────────┐
            │     Revoked      │
            │ entry / wipe     │
            │   secure_storage │
            └────────┬─────────┘
                     │
                     ▼
                    (*)
```

### 2.1 전이 트리거 정리

| 전이 | 이벤트 | 액션 |
|---|---|---|
| Issued → Active | 첫 API 요청 | (없음) |
| Active → ExpiringSoon | TTL 60s 미만 | Flutter 백그라운드 refresh 예약 |
| ExpiringSoon → Active | refresh 성공 | 새 access·refresh 저장 |
| Active → Expired | exp 도달 | 401 응답 |
| Expired → Active | refresh 사용 | 새 페어 발급 |
| * → Revoked | logout / refresh 5회 실패 | secure_storage 삭제 |

---

## SM-3. 사용자 세션 (Login 시도) 상태

```
                    (*)
                     │ 앱 실행
                     ▼
            ┌─────────────────┐
            │   Anonymous     │
            │ (Guest)         │
            │ secure_storage  │
            │   비어있음      │
            └───────┬─────────┘
                    │ 로그인 시도
                    ▼
            ┌─────────────────┐
            │  Authenticating │
            │ POST /login     │
            │ entry / spinner │
            └──┬──────────┬───┘
               │ 200 OK    │ 401
               ▼           ▼
      ┌──────────────┐  ┌──────────────────┐
      │ Authenticated│  │ Failed           │◀──┐
      │ (Member)     │  │ Redis fail_count │   │
      │ JWT 보유     │  │   INCR           │   │
      └──────┬───────┘  └────┬─────────────┘   │
             │               │ count<5: 재시도 │
             │               └─────────────────┘
             │               │ count≥5
             │               ▼
             │       ┌──────────────────┐
             │       │   Locked         │
             │       │ Redis TTL 600s   │
             │       │ 모든 login 거부  │
             │       └────┬─────────────┘
             │            │ TTL 만료
             │            ▼
             │       (Anonymous로 복귀)
             │
             │ logout / 토큰 무효
             ▼
        (Anonymous로 복귀)
```

---

## SM-4. Redis 검색 캐시 엔트리 상태

```
                   (*)
                    │ 첫 검색 (cache miss)
                    ▼
           ┌────────────────────┐
           │      Empty         │
           │ (key 없음)         │
           └─────────┬──────────┘
                     │ SPARQL 응답 도착
                     ▼
           ┌────────────────────┐
           │      Cached        │◀──── 동일 검색 (hit, ~5 ms)
           │ TTL=300s           │
           │ value=SearchResult │
           └─────────┬──────────┘
                     │
              ┌──────┴──────┐
              │             │
              │ TTL 만료     │ Admin 곡 등록 (UC11) →
              │             │ "search:*" 패턴 DEL
              ▼             ▼
        ┌──────────┐  ┌──────────┐
        │ Expired  │  │ Evicted  │
        │ (자동)    │  │ (수동)    │
        └────┬─────┘  └────┬─────┘
             │             │
             └──────┬──────┘
                    ▼
                  (*)
            (다음 miss로 사이클 재시작)
```

---

## SM-5. ML 추론 작업 상태

```
              (*)
               │ B-script 시작
               ▼
       ┌────────────────┐
       │     Queued     │
       │ jsonl 적재 대기 │
       └────────┬───────┘
                │ 모델 로드 완료
                ▼
       ┌────────────────┐
       │    Loading     │
       │ 5 PLM 가중치   │
       │ GPU 메모리 할당│
       └────────┬───────┘
                │ ready
                ▼
       ┌────────────────┐
       │   Predicting   │◀──── 다음 sentence
       │ batch=64       │
       │ do / forward   │
       └────────┬───────┘
                │ batch 완료
                ▼
       ┌────────────────┐
       │   Voting       │
       │ Per-emo soft   │
       │   weighted     │
       └────────┬───────┘
                │ argmax
                ▼
       ┌────────────────┐
       │    Tagged      │
       │ emotion + conf │
       └────────┬───────┘
                │ 모든 sentence 끝
                ▼
       ┌────────────────┐         ┌────────────────┐
       │   Serializing  │────────▶│    Loaded      │
       │ → Turtle       │ POST    │ Fuseki 200 OK  │
       └────────────────┘  /data  └────────┬───────┘
                                           │
                                           ▼
                                          (*)
```

---

## 6. PlantUML 변환 예시 (참고)

```plantuml
@startuml SM-1-Song
[*] --> Draft : POST /v1/songs
Draft --> MetadataLoaded : KG INSERT
MetadataLoaded --> AutoTagging : B 자동 태깅
AutoTagging --> AutoTagged : conf >= 0.5
AutoTagging --> HumanReview : conf < 0.5
HumanReview --> Published : Admin 수동 태깅
AutoTagged --> Published : similarTo 계산
Published --> Deleted : Admin DELETE
Deleted --> [*]
@enduml

@startuml SM-2-JWT
[*] --> Issued : login 성공
Issued --> Active : 첫 요청
Active --> ExpiringSoon : exp - now <= 60s
ExpiringSoon --> Active : refresh 성공
Active --> Expired : exp 도달
Expired --> Active : refresh 사용
Active --> Revoked : logout
Expired --> Revoked : refresh 만료
Revoked --> [*]
@enduml
```

---

## 7. 상태 다이어그램 ↔ 다른 UML 매핑

| 상태 다이어그램 | 관련 클래스 (01) | 관련 UC (02) | 관련 Sequence (03) |
|---|---|---|---|
| SM-1 Song | Song, LyricSentence | UC11, UC13 | SD-3 |
| SM-2 JWT | JwtService, TokenPair | UC2, UC9, UC10 | SD-1 |
| SM-3 Session | AuthService | UC1, UC2 | SD-1 |
| SM-4 Cache | RedisClient | UC3, UC4 | SD-2, SD-4 |
| SM-5 ML 작업 | (B 스크립트) | UC13 | SD-3 |
