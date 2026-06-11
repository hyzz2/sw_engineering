import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';

import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

/// 스플래시 화면 — 로고 음파 + 브랜드 3색 그라데이션 + 자동 라우팅
class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  late final Animation<double> _fadeAnim;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 800),
    );
    _fadeAnim = CurvedAnimation(parent: _controller, curve: Curves.easeIn);
    _controller.forward();

    Future.delayed(const Duration(seconds: 2), () {
      if (mounted) context.go(RoutePaths.login);
    });
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(color: AppColors.white),
        child: Center(
          child: FadeTransition(
            opacity: _fadeAnim,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                // 메인 로고 — 사용자 지정 main-logo.png
                Image.asset(
                  'assets/images/main-logo.png',
                  width: 280,
                  fit: BoxFit.contain,
                ),
                const SizedBox(height: 24),
                ShaderMask(
                  shaderCallback: (bounds) =>
                      AppColors.brandGradient.createShader(bounds),
                  child: Text(
                    'MOODIA',
                    style: GoogleFonts.rajdhani(
                      fontSize: AppTypography.displaySmall,
                      fontWeight: FontWeight.w400,
                      color: AppColors.white,
                      letterSpacing: 3.0,
                    ),
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  '감정으로 찾는 나의 노래',
                  style: TextStyle(
                    fontSize: AppTypography.bodyLarge,
                    color: AppColors.grey700,
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
