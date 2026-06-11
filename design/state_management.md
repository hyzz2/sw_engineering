# 상태 관리 결정: Riverpod 채택

## 결론

**flutter_riverpod 2.x** 채택. BloC 대비 이점이 명확하고 Moodia 프로젝트 규모에 적합.

---

## 비교 분석

| 항목 | Riverpod 2.x | BloC / Cubit |
|---|---|---|
| 보일러플레이트 | 낮음 (Provider 1개) | 높음 (Event / State / Bloc 3파일) |
| 학습 곡선 | 낮음~중간 | 중간~높음 |
| 코드 생성 | riverpod_generator (선택) | bloc 코드 생성 별도 |
| 테스트 용이성 | ProviderContainer로 간단 | BlocTest 라이브러리 필요 |
| 비동기 처리 | AsyncNotifier / FutureProvider | Stream + BlocBuilder |
| 전역 상태 접근 | ref.watch / ref.read 어디서나 | context 의존 |
| Flutter 의존성 | 없음 (순수 Dart 가능) | flutter_bloc 필요 |
| 커뮤니티 | 활발 (Remi Rousselet) | 활발 (Felix Anglim) |

---

## Moodia 사용 패턴

```dart
// 테마 모드 — StateProvider
final themeModeProvider = StateProvider<ThemeMode>((ref) => ThemeMode.system);

// 검색 결과 — FutureProvider (D API 연동 시)
// final searchResultsProvider = FutureProvider.family<List<Song>, String>((ref, query) async {
//   return ref.read(apiClientProvider).searchSongs(query);
// });

// 인증 상태 — AsyncNotifierProvider (추후)
// final authStateProvider = AsyncNotifierProvider<AuthNotifier, AuthState>(AuthNotifier.new);
```

---

## BloC을 선택하지 않은 이유

1. **팀 규모**: 4인 소규모 팀에서 BloC의 엄격한 분리는 오버엔지니어링.
2. **개발 속도**: 스프린트 기반 빠른 프로토타이핑에 Riverpod이 유리.
3. **코드량**: BloC은 기능 1개당 파일 3개 이상 → Riverpod은 1~2개.
4. **의존성**: Riverpod은 Flutter 없이도 동작 → 서비스 레이어 단위 테스트 쉬움.

---

## 참고

- [Riverpod 공식 문서](https://riverpod.dev)
- [flutter_riverpod pub.dev](https://pub.dev/packages/flutter_riverpod)
