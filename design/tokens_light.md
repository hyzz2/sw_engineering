# 디자인 토큰 — 라이트 모드

> 소스: `moodia_app/lib/theme/app_colors.dart`, `light_theme.dart`, `app_typography.dart`

---

## 컬러 토큰

| 토큰 | HEX | 용도 |
|---|---|---|
| `brandPink` | `#FF6B9D` | Primary, 강조, 버튼, 아이콘 |
| `brandOrange` | `#FF8C42` | Secondary, 그라데이션 끝 |
| `brandMid` | `#FF7D70` | Tertiary, 중간 그라데이션 |
| `background` | `#FFFFFF` | Scaffold 배경 |
| `surface` | `#FFFFFF` | 카드, 시트 |
| `surfaceVariant` | `#F5F5F5` | 입력 필드 배경, 칩 |
| `onSurface` | `#212121` | 본문 텍스트 |
| `onSurface60` | `#212121` @ 60% | 보조 텍스트 |
| `outline` | `#E0E0E0` | 구분선, 비활성 테두리 |
| `focusedBorder` | `#FF6B9D` | 입력 포커스 테두리 |
| `error` | `#CF6679` | 에러 상태 |
| `success` | `#66BB6A` | 성공 상태 |
| `warning` | `#FFA726` | 경고 상태 |

### 그라데이션

```
brandGradient: topLeft(#FF6B9D) → bottomRight(#FF8C42)
```

---

## 타이포그래피 토큰

| 토큰 | 크기 | 굵기 | 용도 |
|---|---|---|---|
| `displaySmall` | 36sp | Bold (700) | 스플래시 앱 이름 |
| `headlineLarge` | 32sp | Bold | 로그인 타이틀 |
| `headlineMedium` | 28sp | Bold | 섹션 대제목 |
| `headlineSmall` | 24sp | Bold | 곡 상세 제목 |
| `titleLarge` | 22sp | SemiBold (600) | AppBar 제목 |
| `titleMedium` | 16sp | SemiBold | 버튼, 카드 제목 |
| `titleSmall` | 14sp | Medium (500) | 부제목 |
| `bodyLarge` | 16sp | Regular (400) | 본문 |
| `bodyMedium` | 14sp | Regular | 일반 텍스트 |
| `bodySmall` | 12sp | Regular | 캡션, 메타 |
| `labelMedium` | 12sp | Medium | 칩, 배지 |

---

## 간격(Spacing) 토큰

| 토큰 | 값 | 용도 |
|---|---|---|
| `xs` | 4dp | 아이콘-텍스트 사이 |
| `sm` | 8dp | 컴포넌트 내부 패딩 |
| `md` | 12dp | 카드 간격 |
| `lg` | 16dp | 화면 좌우 패딩, 섹션 간격 |
| `xl` | 24dp | 섹션 상단 마진 |
| `xxl` | 32dp | 로그인 폼 상단 여백 |
| `xxxl` | 48dp | 스플래시 여백 |

---

## 반경(Border Radius) 토큰

| 토큰 | 값 | 용도 |
|---|---|---|
| `radiusSm` | 8dp | 칩, 작은 컨테이너 |
| `radiusMd` | 12dp | 버튼, 입력 필드 |
| `radiusLg` | 16dp | 카드, 앨범 아트 |
| `radiusFull` | 999dp | 아바타, 원형 버튼 |

---

## 그림자(Elevation)

| 컴포넌트 | elevation | shadowColor |
|---|---|---|
| 카드 | 2dp | brandPink @ 15% |
| BottomNav | 8dp | black @ 10% |
| FAB | 6dp | brandPink @ 20% |
