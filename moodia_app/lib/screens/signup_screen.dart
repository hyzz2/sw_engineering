import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:go_router/go_router.dart';

import '../api/api_client.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

/// 회원가입 화면 — 로그인 화면과 동일한 톤(brandGradient, ShaderMask 로고).
/// D 백엔드 `/v1/auth/signup` 호출. 같은 origin이라 CORS 무관.
class SignupScreen extends ConsumerStatefulWidget {
  const SignupScreen({super.key});

  @override
  ConsumerState<SignupScreen> createState() => _SignupScreenState();
}

class _SignupScreenState extends ConsumerState<SignupScreen> {
  final _formKey = GlobalKey<FormState>();
  final _emailCtrl = TextEditingController();
  final _passwordCtrl = TextEditingController();
  final _passwordCheckCtrl = TextEditingController();
  final _nicknameCtrl = TextEditingController();
  bool _obscurePassword = true;
  bool _obscurePasswordCheck = true;
  bool _loading = false;
  String? _errorMessage;

  String get _apiBaseUrl {
    if (kIsWeb) {
      return '${Uri.base.origin}/v1'; // 동일 origin
    }
    return 'http://localhost:8080/v1';
  }

  Future<void> _submit() async {
    if (!(_formKey.currentState?.validate() ?? false)) return;
    setState(() {
      _loading = true;
      _errorMessage = null;
    });
    try {
      final client = ApiClient(baseUrl: _apiBaseUrl);
      await client.signup(
        email: _emailCtrl.text.trim(),
        password: _passwordCtrl.text,
        nickname: _nicknameCtrl.text.trim(),
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('회원가입이 완료되었습니다. 로그인해주세요.')),
      );
      context.go(RoutePaths.login);
    } catch (e) {
      setState(() => _errorMessage = _formatError(e));
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  String _formatError(Object e) {
    final s = e.toString();
    if (s.contains('409')) return '이미 사용 중인 아이디입니다.';
    if (s.contains('connection') || s.contains('SocketException')) {
      return '서버에 연결할 수 없습니다. 잠시 후 다시 시도해주세요.';
    }
    return '회원가입에 실패했습니다. (${s.length > 60 ? s.substring(0, 60) : s})';
  }

  @override
  void dispose() {
    _emailCtrl.dispose();
    _passwordCtrl.dispose();
    _passwordCheckCtrl.dispose();
    _nicknameCtrl.dispose();
    super.dispose();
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
                // 뒤로가기
                IconButton(
                  padding: EdgeInsets.zero,
                  alignment: Alignment.centerLeft,
                  icon: const Icon(Icons.arrow_back),
                  onPressed: () => context.go(RoutePaths.login),
                ),
                const SizedBox(height: 16),

                // 메인 로고
                Center(
                  child: Image.asset(
                    'assets/images/main-logo.png',
                    width: 160,
                    fit: BoxFit.contain,
                  ),
                ),
                const SizedBox(height: 12),
                // 헤더 — login_screen과 동일한 ShaderMask + brandGradient
                ShaderMask(
                  shaderCallback: (bounds) =>
                      AppColors.brandGradient.createShader(bounds),
                  child: Text(
                    'MOODIA',
                    style: GoogleFonts.rajdhani(
                      fontSize: AppTypography.headlineLarge,
                      fontWeight: FontWeight.w400,
                      color: AppColors.white,
                      letterSpacing: 1.5,
                    ),
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  '함께 시작해요',
                  style: theme.textTheme.bodyMedium?.copyWith(
                    color: theme.colorScheme.onSurface.withOpacity(0.6),
                  ),
                ),
                const SizedBox(height: 48),

                // 아이디
                TextFormField(
                  controller: _emailCtrl,
                  decoration: const InputDecoration(
                    hintText: '아이디 (3~50자)',
                    prefixIcon: Icon(Icons.person_outline),
                  ),
                  validator: (v) {
                    if (v == null || v.isEmpty) return '아이디를 입력해주세요';
                    if (v.length < 3) return '아이디는 3자 이상이어야 합니다';
                    return null;
                  },
                ),
                const SizedBox(height: 12),

                // 비밀번호
                TextFormField(
                  controller: _passwordCtrl,
                  obscureText: _obscurePassword,
                  decoration: InputDecoration(
                    hintText: '비밀번호 (8자 이상)',
                    prefixIcon: const Icon(Icons.lock_outlined),
                    suffixIcon: IconButton(
                      icon: Icon(_obscurePassword
                          ? Icons.visibility_off_outlined
                          : Icons.visibility_outlined),
                      onPressed: () => setState(() => _obscurePassword = !_obscurePassword),
                    ),
                  ),
                  validator: (v) =>
                      (v == null || v.length < 8) ? '비밀번호는 8자 이상이어야 합니다' : null,
                ),
                const SizedBox(height: 12),

                // 비밀번호 확인
                TextFormField(
                  controller: _passwordCheckCtrl,
                  obscureText: _obscurePasswordCheck,
                  decoration: InputDecoration(
                    hintText: '비밀번호 확인',
                    prefixIcon: const Icon(Icons.lock_outlined),
                    suffixIcon: IconButton(
                      icon: Icon(_obscurePasswordCheck
                          ? Icons.visibility_off_outlined
                          : Icons.visibility_outlined),
                      onPressed: () => setState(() => _obscurePasswordCheck = !_obscurePasswordCheck),
                    ),
                  ),
                  validator: (v) =>
                      v != _passwordCtrl.text ? '비밀번호가 일치하지 않습니다' : null,
                ),
                const SizedBox(height: 12),

                // 닉네임
                TextFormField(
                  controller: _nicknameCtrl,
                  decoration: const InputDecoration(
                    hintText: '닉네임',
                    prefixIcon: Icon(Icons.person_outlined),
                  ),
                  validator: (v) =>
                      (v == null || v.trim().isEmpty) ? '닉네임을 입력해주세요' : null,
                ),
                const SizedBox(height: 24),

                if (_errorMessage != null) ...[
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppColors.brandPink.withOpacity(0.08),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: AppColors.brandPink.withOpacity(0.3)),
                    ),
                    child: Text(
                      _errorMessage!,
                      style: TextStyle(color: AppColors.brandPink, fontSize: AppTypography.bodySmall),
                    ),
                  ),
                  const SizedBox(height: 16),
                ],

                // 회원가입 버튼 (그라데이션 — login_screen과 동일)
                SizedBox(
                  width: double.infinity,
                  height: 52,
                  child: DecoratedBox(
                    decoration: BoxDecoration(
                      gradient: AppColors.brandGradient,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: ElevatedButton(
                      onPressed: _loading ? null : _submit,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.transparent,
                        shadowColor: Colors.transparent,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                      ),
                      child: _loading
                          ? const SizedBox(
                              width: 22,
                              height: 22,
                              child: CircularProgressIndicator(strokeWidth: 2.5, color: Colors.white),
                            )
                          : Text(
                              '회원가입',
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

                // 로그인 링크
                Center(
                  child: TextButton(
                    onPressed: () => context.go(RoutePaths.login),
                    child: Text(
                      '이미 계정이 있으신가요? 로그인',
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
