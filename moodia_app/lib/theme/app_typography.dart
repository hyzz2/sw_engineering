import 'package:flutter/material.dart';

/// Moodia 타이포그래피 토큰
///
/// Material 3 TextTheme 슬롯에 대응하는 크기·굵기 정의.
/// 실제 TextTheme 바인딩은 light_theme.dart / dark_theme.dart 에서 수행.
abstract final class AppTypography {
  // ── Font family ───────────────────────────────────────────────────
  /// 기본 폰트 (시스템 sans-serif; 추후 Google Fonts로 교체 가능)
  static const String fontFamily = 'Pretendard';

  // ── Font sizes ────────────────────────────────────────────────────
  static const double displayLarge = 57.0;
  static const double displayMedium = 45.0;
  static const double displaySmall = 36.0;

  static const double headlineLarge = 32.0;
  static const double headlineMedium = 28.0;
  static const double headlineSmall = 24.0;

  static const double titleLarge = 22.0;
  static const double titleMedium = 16.0;
  static const double titleSmall = 14.0;

  static const double bodyLarge = 16.0;
  static const double bodyMedium = 14.0;
  static const double bodySmall = 12.0;

  static const double labelLarge = 14.0;
  static const double labelMedium = 12.0;
  static const double labelSmall = 11.0;

  // ── Font weights ──────────────────────────────────────────────────
  static const FontWeight bold = FontWeight.w700;
  static const FontWeight semiBold = FontWeight.w600;
  static const FontWeight medium = FontWeight.w500;
  static const FontWeight regular = FontWeight.w400;
  static const FontWeight light = FontWeight.w300;

  // ── Letter spacing ────────────────────────────────────────────────
  static const double tight = -0.5;
  static const double normal = 0.0;
  static const double wide = 0.5;
  static const double wider = 1.0;

  // ── Line heights (as height multiplier) ───────────────────────────
  static const double lineHeightTight = 1.2;
  static const double lineHeightNormal = 1.5;
  static const double lineHeightLoose = 1.8;

  // ── Convenience TextStyle builders ───────────────────────────────
  static TextStyle headline(Color color) => TextStyle(
        fontSize: headlineMedium,
        fontWeight: bold,
        color: color,
        letterSpacing: tight,
        height: lineHeightTight,
      );

  static TextStyle body(Color color) => TextStyle(
        fontSize: bodyMedium,
        fontWeight: regular,
        color: color,
        height: lineHeightNormal,
      );

  static TextStyle label(Color color) => TextStyle(
        fontSize: labelMedium,
        fontWeight: medium,
        color: color,
        letterSpacing: wide,
      );
}
