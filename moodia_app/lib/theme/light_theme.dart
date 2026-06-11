import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'app_colors.dart';
import 'app_typography.dart';

/// Moodia 라이트 테마
///
/// 프로토타입: 흰 배경 + 핑크/오렌지 그라데이션 강조.
ThemeData buildLightTheme() {
  const ColorScheme scheme = ColorScheme(
    brightness: Brightness.light,
    // Primary — 브랜드 핑크
    primary: AppColors.brandPink,
    onPrimary: AppColors.white,
    primaryContainer: Color(0xFFFFD6E8),
    onPrimaryContainer: Color(0xFF5A0020),
    // Secondary — 브랜드 오렌지
    secondary: AppColors.brandOrange,
    onSecondary: AppColors.white,
    secondaryContainer: Color(0xFFFFDCC4),
    onSecondaryContainer: Color(0xFF5A2300),
    // Tertiary
    tertiary: AppColors.brandMid,
    onTertiary: AppColors.white,
    tertiaryContainer: Color(0xFFFFDFD6),
    onTertiaryContainer: Color(0xFF5A1200),
    // Error
    error: AppColors.error,
    onError: AppColors.white,
    errorContainer: Color(0xFFFFDAD6),
    onErrorContainer: Color(0xFF410002),
    // Surface
    surface: AppColors.white,
    onSurface: AppColors.grey900,
    surfaceContainerHighest: AppColors.grey100,
    // Outline
    outline: AppColors.grey300,
    outlineVariant: AppColors.grey200,
    // Scrim / shadow
    scrim: AppColors.black,
    inverseSurface: AppColors.grey900,
    onInverseSurface: AppColors.grey100,
    inversePrimary: AppColors.brandPink,
  );

  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: AppColors.white,
    // 한글 본문 — Gothic A1
    textTheme: GoogleFonts.gothicA1TextTheme(),
    primaryTextTheme: GoogleFonts.gothicA1TextTheme(),
    // AppBar
    appBarTheme: AppBarTheme(
      backgroundColor: AppColors.white,
      foregroundColor: AppColors.grey900,
      elevation: 0,
      centerTitle: true,
      titleTextStyle: TextStyle(
        fontSize: AppTypography.titleLarge,
        fontWeight: AppTypography.semiBold,
        color: AppColors.grey900,
      ),
    ),
    // Card
    cardTheme: CardThemeData(
      color: AppColors.white,
      elevation: 2,
      shadowColor: AppColors.brandPink.withOpacity(0.15),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
    ),
    // ElevatedButton — 그라데이션은 CustomButton 위젯에서 직접 처리
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        backgroundColor: AppColors.brandPink,
        foregroundColor: AppColors.white,
        elevation: 0,
        minimumSize: const Size(double.infinity, 52),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
        ),
        textStyle: TextStyle(
          fontSize: AppTypography.titleMedium,
          fontWeight: AppTypography.semiBold,
        ),
      ),
    ),
    // InputDecoration
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: AppColors.grey100,
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: BorderSide.none,
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: AppColors.brandPink, width: 1.5),
      ),
      hintStyle: TextStyle(color: AppColors.grey500, fontSize: AppTypography.bodyMedium),
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
    ),
    // BottomNavigationBar
    bottomNavigationBarTheme: const BottomNavigationBarThemeData(
      backgroundColor: AppColors.white,
      selectedItemColor: AppColors.brandPink,
      unselectedItemColor: AppColors.grey400,
      type: BottomNavigationBarType.fixed,
      elevation: 8,
    ),
    // Divider
    dividerTheme: const DividerThemeData(
      color: AppColors.grey200,
      thickness: 1,
      space: 1,
    ),
    // FloatingActionButton
    floatingActionButtonTheme: const FloatingActionButtonThemeData(
      backgroundColor: AppColors.brandPink,
      foregroundColor: AppColors.white,
    ),
  );
}
