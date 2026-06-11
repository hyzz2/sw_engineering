import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'routes/app_router.dart';
import 'theme/app_theme.dart';

void main() {
  runApp(
    const ProviderScope(
      child: MoodiaApp(),
    ),
  );
}

class MoodiaApp extends ConsumerWidget {
  const MoodiaApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final themeMode = ref.watch(themeModeProvider);
    final router = ref.watch(appRouterProvider);

    return MaterialApp.router(
      title: 'Moodia',
      debugShowCheckedModeBanner: false,

      // 라이트 테마
      theme: AppTheme.light(),

      // 다크 테마
      darkTheme: AppTheme.dark(),

      // 시스템 또는 앱 내 설정에 따른 테마 모드
      themeMode: themeMode,

      // go_router 연결
      routerConfig: router,
    );
  }
}
