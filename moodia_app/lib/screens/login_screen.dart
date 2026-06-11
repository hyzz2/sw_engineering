import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';

import '../api/api_client.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

/// 로그인 화면 (Placeholder)
///
/// TODO (D 백엔드 연동 후):
///   - POST /auth/login → JWT 수신 → flutter_secure_storage 저장
///   - 소셜 로그인 버튼 (추후 기획 확정 후 추가)
class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  late final ApiClient _api = ApiClient(
      baseUrl: kIsWeb ? '${Uri.base.origin}/v1' : 'http://localhost:8080/v1');
  bool _obscurePassword = true;
  bool _loading = false;

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  Future<void> _onLogin() async {
    if (!(_formKey.currentState?.validate() ?? false)) return;
    setState(() => _loading = true);
    try {
      await _api.login(
          email: _emailController.text.trim(), password: _passwordController.text);
      if (!mounted) return;
      context.go(RoutePaths.home);
    } catch (e) {
      if (!mounted) return;
      final s = e.toString();
      String msg = '로그인에 실패했습니다.';
      if (s.contains('401')) msg = '아이디 또는 비밀번호가 올바르지 않습니다.';
      if (s.contains('429')) msg = '로그인 시도 횟수 초과 — 잠시 후 다시 시도하세요.';
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(
          backgroundColor: AppColors.brandPink, content: Text(msg)));
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 40),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const SizedBox(height: 32),
                // 메인 로고
                Center(
                  child: Image.asset(
                    'assets/images/main-logo.png',
                    width: 200,
                    fit: BoxFit.contain,
                  ),
                ),
                const SizedBox(height: 16),
                // 헤더
                ShaderMask(
                  shaderCallback: (bounds) =>
                      AppColors.brandGradient.createShader(bounds),
                  child: Text(
                    'MOODIA',
                    style: GoogleFonts.rajdhani(
                      fontSize: AppTypography.headlineLarge,
                      fontWeight: FontWeight.w400,
                      color: AppColors.white,
                      letterSpacing: 2.0,
                    ),
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  '감정으로 찾는 나의 노래',
                  style: theme.textTheme.bodyMedium
                      ?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.6)),
                ),
                const SizedBox(height: 48),

                // 아이디 필드
                TextFormField(
                  controller: _emailController,
                  decoration: const InputDecoration(
                    hintText: '아이디',
                    prefixIcon: Icon(Icons.person_outline),
                  ),
                  validator: (v) =>
                      (v == null || v.isEmpty) ? '아이디를 입력해주세요' : null,
                ),
                const SizedBox(height: 12),

                // 비밀번호 필드
                TextFormField(
                  controller: _passwordController,
                  obscureText: _obscurePassword,
                  decoration: InputDecoration(
                    hintText: '비밀번호',
                    prefixIcon: const Icon(Icons.lock_outlined),
                    suffixIcon: IconButton(
                      icon: Icon(_obscurePassword
                          ? Icons.visibility_off_outlined
                          : Icons.visibility_outlined),
                      onPressed: () =>
                          setState(() => _obscurePassword = !_obscurePassword),
                    ),
                  ),
                  validator: (v) =>
                      (v == null || v.length < 6) ? '비밀번호는 6자 이상이어야 합니다' : null,
                ),
                const SizedBox(height: 32),

                // 로그인 버튼 (그라데이션)
                SizedBox(
                  width: double.infinity,
                  height: 52,
                  child: DecoratedBox(
                    decoration: BoxDecoration(
                      gradient: AppColors.brandGradient,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: ElevatedButton(
                      onPressed: _onLogin,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.transparent,
                        shadowColor: Colors.transparent,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                      ),
                      child: Text(
                        '로그인',
                        style: TextStyle(
                          fontSize: AppTypography.titleMedium,
                          fontWeight: AppTypography.semiBold,
                          color: AppColors.white,
                        ),
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 16),

                // 회원가입 링크
                Center(
                  child: TextButton(
                    onPressed: () => context.go(RoutePaths.signup),
                    child: Text(
                      '계정이 없으신가요? 회원가입',
                      style: TextStyle(
                        color: AppColors.brandPink,
                        fontSize: AppTypography.bodySmall,
                      ),
                    ),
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
