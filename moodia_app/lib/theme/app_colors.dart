import 'package:flutter/material.dart';

/// Moodia 컬러 토큰 — 사용자 지정 3색 그라데이션
/// (#F72798 핑크 → #F57D1F 오렌지 → #EBF400 옐로우)
abstract final class AppColors {
  // ── Brand 3-stop gradient (사용자 지정) ─────────────────────────────
  static const Color brandPink = Color(0xFFF72798);
  static const Color brandOrange = Color(0xFFF57D1F);
  static const Color brandYellow = Color(0xFFEBF400);

  /// 호환용 alias (기존 코드 brandMid 사용처)
  static const Color brandMid = brandOrange;

  // ── Neutral ───────────────────────────────────────────────────────
  static const Color white = Color(0xFFFFFFFF);
  static const Color black = Color(0xFF000000);
  static const Color grey100 = Color(0xFFF5F5F5);
  static const Color grey200 = Color(0xFFEEEEEE);
  static const Color grey300 = Color(0xFFE0E0E0);
  static const Color grey400 = Color(0xFFBDBDBD);
  static const Color grey500 = Color(0xFF9E9E9E);
  static const Color grey600 = Color(0xFF757575);
  static const Color grey700 = Color(0xFF616161);
  static const Color grey800 = Color(0xFF424242);
  static const Color grey900 = Color(0xFF212121);

  // ── Dark surface palette ──────────────────────────────────────────
  static const Color darkBackground = Color(0xFF0A0A0A);
  static const Color darkSurface = Color(0xFF1A1A1A);
  static const Color darkSurface2 = Color(0xFF242424);

  // ── Semantic ──────────────────────────────────────────────────────
  static const Color error = Color(0xFFCF6679);
  static const Color success = Color(0xFF66BB6A);
  static const Color warning = Color(0xFFFFA726);

  // ── Gradient presets (3색) ────────────────────────────────────────
  /// 메인 브랜드 그라데이션 (대각선)
  static const LinearGradient brandGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [brandPink, brandOrange, brandYellow],
    stops: [0.0, 0.5, 1.0],
  );

  /// 가로 그라데이션 (버튼·강조 라인용)
  static const LinearGradient brandGradientHorizontal = LinearGradient(
    begin: Alignment.centerLeft,
    end: Alignment.centerRight,
    colors: [brandPink, brandOrange, brandYellow],
    stops: [0.0, 0.5, 1.0],
  );

  /// 부드러운 배경용 (투명도 적용 그라데이션)
  static LinearGradient softBackgroundGradient({double opacity = 0.10}) => LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: [
          brandPink.withOpacity(opacity),
          brandOrange.withOpacity(opacity * 0.6),
          brandYellow.withOpacity(opacity),
        ],
      );
}
