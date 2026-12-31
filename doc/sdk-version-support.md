# Choosing a Dart or Flutter version

For a service, start with the [latest stable Dart SDK](https://dart.dev/get-dart/archive).
For a Flutter app, check the Dart version bundled with your Flutter release.
Installing a separate Dart SDK does not change the compiler used by Flutter.

## Published packages and CI

| Package | Release | Dart constraint | Minimum tested | Other test channels |
| --- | --- | --- | --- | --- |
| [Server](../packages/openfeature_dart_server_sdk/README.md) | 0.1.0 | `^3.12.2` | 3.12.2 | Stable, beta |
| [Client](../packages/openfeature_dart_client_sdk/README.md) | 0.0.1 | `^3.10.0` | 3.10.0 | Stable, beta |

The [package tests](../.github/workflows/pr-test.yaml) run on Linux, macOS
and Windows. The [client evidence workflow](../.github/workflows/client-conformance.yaml)
also exercises the VM and Chrome on Dart 3.10.0 and stable. Beta jobs give
early warning of regressions. These jobs do not cover every intermediate
minor or every Flutter runtime.

## Upgrade planning

These rolling test priorities are proposed for maintainer review. The
published constraints above still apply. Count stable **Dart minor releases**.
A patch release does not move the window.

- **Server** — Target the latest stable minor for new deployments. Keep the
  previous minor in the migration window until the next stable minor arrives.
  With Dart 3.14 current, move services from 3.13 to 3.14 during this overlap.
- **Client** — Plan for the current minor and three preceding minors. With
  Dart 3.14 current, that spans 3.11 through 3.14. Keep testing 3.10.0 while
  the client package declares that minimum.

Before raising either minimum, announce the effective release and date, last
compatible package version and upgrade steps in the release notes. Check the
application and provider constraints together. The minimums remain unchanged.

## Flutter compatibility

The client is pure Dart. The [Flutter SDK archive](https://docs.flutter.dev/install/archive)
lists the bundled Dart SDK for each release. As of December 2026, these Flutter lines
include a compatible Dart SDK. Check the exact patch when a dependency
requires a minimum such as 3.12.2.

| Flutter line | Bundled Dart minor | Meets the client Dart constraint |
| --- | --- | --- |
| 3.38 | 3.10 | Yes |
| 3.41 | 3.11 | Yes |
| 3.44 | 3.12 | Yes |
| 3.47 | 3.13 | Yes |
| 3.50 | 3.14 | Yes |

Flutter 3.38 still meets the declared minimum even though its Dart minor is
outside the proposed four-minor window. Providers and other dependencies may
require newer versions. Check [platform acceptance](client-platform-acceptance.md)
for runtime testing and [provider validation](client-provider-validation.md)
for the separate provider checks.

## Try the quick starts

Use a clean application for each package. Copy the dependency and the first
Dart example from its README into the application pubspec and `bin/main.dart`,
respectively. Resolve without dependency overrides.

```sh
dart --version
dart pub get
dart pub deps
dart analyze
dart run bin/main.dart
```

The application prints `new-checkout=true greeting=Welcome`. Run the examples
at the declared minimum and on current stable when reviewing a release.

For an existing Flutter app, check the actual toolchain and resolved packages
before running its tests.

```sh
flutter --version
flutter pub get
flutter pub deps
flutter analyze
flutter test
```
