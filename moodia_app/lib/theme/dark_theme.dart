import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'app_colors.dart';
import 'app_typography.dart';

/// Moodia 다크 테마
///
/// 프로토타입: 순수 검정 배경(#0A0A0A) + 핑크/오렌지 강조.
ThemeData buildDarkTheme() {
  const ColorScheme scheme = ColorScheme(
    brightness: Brightness.dark,
    // Primary — 브랜드 핑크 (다크에서 더 밝게)
    primary: AppColors.brandPink,
    onPrimary: AppColors.black,
    primaryContainer: Color(0xFF7A003A),
    onPrimaryContainer: Color(0xFFFFD6E8),
    // Secondary — 브랜드 오렌지
    secondary: AppColors.brandOrange,
    onSecondary: AppColors.black,
    secondaryContainer: Color(0xFF7A3000),
    onSecondaryContainer: Color(0xFFFFDCC4),
    // Tertiary
    tertiary: AppColors.brandMid,
    onTertiary: AppColors.black,
    tertiaryContainer: Color(0xFF7A2000),
    onTertiaryContainer: Color(0xFFFFDFD6),
    // Error
    error: Color(0xFFFFB4AB),
    onError: Color(0xFF690005),
    errorContainer: Color(0xFF93000A),
    onErrorContainer: Color(0xFFFFDAD6),
    // Surface — 검정 계열
    surface: AppColors.darkBackground,
    onSurface: AppColors.grey100,
    surfaceContainerHighest: AppColors.darkSurface2,
    // Outline
    outline: AppColors.grey700,
    outlineVariant: AppColors.grey800,
    // Scrim / shadow
    scrim: AppColors.black,
    inverseSurface: AppColors.grey100,
    onInverseSurface: AppColors.grey900,
    inversePrimary: Color(0xFF9A0040),
  );

  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: AppColors.darkBackground,
    textTheme: GoogleFonts.gothicA1TextTheme(ThemeData(brightness: Brightness.dark).textTheme),
    primaryTextTheme: GoogleFonts.gothicA1TextTheme(ThemeData(brightness: Brightness.dark).textTheme),
    // AppBar
    appBarTheme: AppBarTheme(
      backgroundColor: AppColors.darkBackground,
      foregroundColor: AppColors.grey100,
      elevation: 0,
      centerTitle: true,
      titleTextStyle: TextStyle(
        fontSize: AppTypography.titleLarge,
        fontWeight: AppTypography.semiBold,
        color: AppColors.grey100,
      ),
    ),
    // Card
    cardTheme: CardThemeData(
      color: AppColors.darkSurface,
      elevation: 4,
      shadowColor: AppColors.brandPink.withOpacity(0.2),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
    ),
    // ElevatedButton
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        backgroundColor: AppColors.brandPink,
        foregroundColor: AppColors.black,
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
      fillColor: AppColors.darkSurface,
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: BorderSide.none,
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: AppColors.brandPink, width: 1.5),
      ),
      hintStyle: TextStyle(color: AppColors.grey600, fontSize: AppTypography.bodyMedium),
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
    ),
    // BottomNavigationBar
    bottomNavigationBarTheme: const BottomNavigationBarThemeData(
      backgroundColor: AppColors.darkSurface,
      selectedItemColor: AppColors.brandPink,
      unselectedItemColor: AppColors.grey600,
      type: BottomNavigationBarType.fixed,
      elevation: 8,
    ),
    // Divider
    dividerTheme: const DividerThemeData(
      color: AppColors.grey800,
      thickness: 1,
      space: 1,
    ),
    // FloatingActionButton
    floatingActionButtonTheme: const FloatingActionButtonThemeData(
      backgroundColor: AppColors.brandPink,
      foregroundColor: AppColors.black,
    ),
  );
}
