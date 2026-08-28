// Central place for environment-specific API config, per core/README.md.
// Swap baseUrl depending on where the app is running:
//   - iOS simulator / desktop / web  -> http://localhost:8000
//   - Android emulator               -> http://10.0.2.2:8000 (maps to host's localhost)
//   - physical device on same LAN    -> http://<your-machine-LAN-ip>:8000
class ApiConstants {
  ApiConstants._(); // no instances — static-only holder

  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://localhost:8000',
  );

  static const String apiV1 = '$baseUrl/api/v1';
  static const String routesComputeEndpoint = '$apiV1/routes/compute';
}