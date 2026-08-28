// Vayu entrypoint. Wraps the app in a ProviderScope (Riverpod) per the
// state-management choice in the architecture doc.
// TODO: MaterialApp/CupertinoApp setup, route to home map screen.
// Vayu entrypoint. Wraps the app in a ProviderScope (Riverpod) per the
// state-management choice in the architecture doc.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'features/routing/presentation/route_map_screen.dart';

void main() {
  runApp(const ProviderScope(child: VayuApp()));
}

class VayuApp extends StatelessWidget {
  const VayuApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Vayu',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorSchemeSeed: Colors.teal,
        useMaterial3: true,
      ),
      home: const RouteMapScreen(),
    );
  }
}