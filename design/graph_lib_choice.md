# 그래프 시각화 라이브러리 선정

## 결론

**1차 채택: `graphview ^1.2.0`**

> 추후 성능 이슈 발생 시 `flutter_force_directed_graph`로 교체 검토.

---

## 후보 비교

| 항목 | graphview | flutter_force_directed_graph |
|---|---|---|
| pub.dev 인기 | ★★★★☆ (likes ~500) | ★★★☆☆ (likes ~120) |
| 최근 업데이트 | 2023 (활발) | 2023 (소규모 유지) |
| 레이아웃 알고리즘 | BuchheimWalker, Sugiyama, FruchtermanReingold | Force-Directed 전용 |
| 인터랙션 | 노드 탭·드래그 지원 | 물리 시뮬레이션 기반 |
| 커스텀 노드 | Widget으로 완전 커스텀 | 제한적 |
| 성능 (노드 수) | ~200 노드 권장 | ~100 노드 권장 |
| Null-safety | 완전 지원 | 완전 지원 |
| 문서/예제 | 풍부 | 빈약 |

---

## 선정 이유 (graphview)

1. **다양한 레이아웃**: Sugiyama(계층적) / FruchtermanReingold(force-directed) 모두 지원 → KG 노드 구조에 유연.
2. **완전한 위젯 커스텀**: Moodia 브랜드 색상(핑크/오렌지 그라데이션) 노드를 Flutter Widget으로 직접 구현 가능.
3. **인터랙션**: 노드 탭 → song_detail 라우팅, 드래그로 그래프 탐색 모두 지원.
4. **문서 품질**: 공식 예제가 풍부해 팀 내 빠른 온보딩 가능.

---

## 구현 계획 (P2)

```
D /search/{id}/graph?hop=2 응답 예시:
{
  "nodes": [{"id": "song:123", "label": "봄날", "type": "Song"}, ...],
  "edges": [{"source": "song:123", "target": "artist:456", "relation": "PERFORMED_BY"}, ...]
}
```

- `graphview.Graph` 객체로 변환 후 `BuchheimWalkerConfiguration` 또는 `FruchtermanReingoldAlgorithm` 적용.
- 노드 색상: Song=핑크, Artist=오렌지, Album=그라데이션, Genre=회색.
- 3-hop 이내, D 응답 3초 이내 제약 준수 (페이지네이션 검토).

---

## 대안 보류 이유 (flutter_force_directed_graph)

- 레이아웃 알고리즘이 force-directed 단일 → 계층 구조 표현 어려움.
- 노드 100개 초과 시 성능 저하 보고 다수.
- 문서 빈약으로 팀 학습 비용 높음.
