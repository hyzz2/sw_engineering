# 디자인 토큰 — 다크 모드

> 소스: `moodia_app/lib/theme/app_colors.dart`, `dark_theme.dart`, `app_typography.dart`

---

## 컬러 토큰

| 토큰 | HEX | 용도 |
|---|---|---|
| `brandPink` | `#FF6B9D` | Primary (라이트와 동일, 어두운 배경에서 대비 충분) |
| `brandOrange` | `#FF8C42` | Secondary |
| `darkBackground` | `#0A0A0A` | Scaffold 배경 (순수 검정에 가까움) |
| `darkSurface` | `#1A1A1A` | 카드, BottomNav 배경 |
| `darkSurface2` | `#242424` | 바텀시트, 2차 컨테이너 |
| `onSurface` | `#F5F5F5` | 본문 텍스트 |
| `onSurface50` | `#F5F5F5` @ 50% | 보조 텍스트 |
| `outline` | `#616161` | 구분선 (grey700) |
| `outlineVariant` | `#424242` | 비활성 테두리 (grey800) |
| `focusedBorder` | `#FF6B9D` | 입력 포커스 테두리 |
| `error` | `#FFB4AB` | 에러 상태 (다크용 밝은 톤) |
| `success` | `#66BB6A` | 성공 상태 |

### 그라데이션

```
brandGradient: topLeft(#FF6B9D) → bottomRight(#FF8C42)
(라이트와 동일 — 어두운 배경에서 더욱 선명하게 표현됨)
```

---

## 타이포그래피 토큰

라이트와 동일한 크기/굵기 사용. 색상만 `onSurface(#F5F5F5)` 계열로 변경.

| 토큰 | 크기 | 굵기 | 다크 색상 |
|---|---|---|---|
| `displaySmall` | 36sp | Bold | `#FFFFFF` |
| `headlineLarge` | 32sp | Bold | `#F5F5F5` |
| `headlineMedium` | 28sp | Bold | `#F5F5F5` |
| `headlineSmall` | 24sp | Bold | `#F5F5F5` |
| `titleLarge` | 22sp | SemiBold | `#F5F5F5` |
| `titleMedium` | 16sp | SemiBold | `#F5F5F5` |
| `bodyLarge` | 16sp | Regular | `#EEEEEE` |
| `bodyMedium` | 14sp | Regular | `#EEEEEE` |
| `bodySmall` | 12sp | Regular | `#9E9E9E` |
| `labelMedium` | 12sp | Medium | `#BDBDBD` |

---

## 간격(Spacing) 토큰

라이트와 동일 (xs=4 / sm=8 / md=12 / lg=16 / xl=24 / xxl=32 / xxxl=48 dp).

---

## 반경(Border Radius) 토큰

라이트와 동일 (sm=8 / md=12 / lg=16 / full=999 dp).

---

## 그림자(Elevation)

다크 모드에서는 그림자 대신 표면 색상 차이로 깊이 표현.

| 컴포넌트 | elevation | shadowColor |
|---|---|---|
| 카드 | 4dp | brandPink @ 20% |
| BottomNav | 8dp | black @ 30% |
| FAB | 6dp | brandPink @ 30% |

---

## WCAG 2.1 AA 대비율 참고

| 조합 | 대비율 | 기준 충족 |
|---|---|---|
| `#F5F5F5` on `#0A0A0A` | ~18:1 | AA/AAA |
| `#FF6B9D` on `#0A0A0A` | ~5.2:1 | AA (대형 텍스트 AAA) |
| `#FF8C42` on `#1A1A1A` | ~4.6:1 | AA |
