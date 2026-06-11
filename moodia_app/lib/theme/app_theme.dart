import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'light_theme.dart';
import 'dark_theme.dart';

/// 앱 전역 ThemeMode 상태 (Riverpod StateProvider)
///
/// 기본값: ThemeMode.system (시스템 설정 따름)
/// 사용 예:
///   ref.read(themeModeProvider.notifier).state = ThemeMode.dark;
final themeModeProvider = StateProvider<ThemeMode>((ref) => ThemeMode.system);

/// 테마 빌더 네임스페이스
abstract final class AppTheme {
  /// 라이트 ThemeData
  static ThemeData light() => buildLightTheme();

  /// 다크 ThemeData
  static ThemeData dark() => buildDarkTheme();
}
