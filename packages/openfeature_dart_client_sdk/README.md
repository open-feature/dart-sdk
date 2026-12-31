# OpenFeature Dart Client SDK

This package is the vendor-neutral OpenFeature SDK for Dart client
applications. It uses the static-context paradigm. It has no Flutter or
`dart:io` dependency.

The client requires Dart `^3.10.0`. Check your provider's constraints as well.

Current package version: `0.0.1`. <!-- x-release-please-version -->

**Release status:** `0.0.1` is the first non-beta client release. The SDK
remains pre-1.0.

This package provides synchronous typed
evaluation, event handlers, hooks, ordered context changes and an in-memory
provider. Pre-1.0 versions do not establish a 1.0 API compatibility commitment.
Consult the conformance matrix and release notes for accepted support scope.

## Install

For Flutter, run `flutter --version` to check the bundled Dart version.
Flutter 3.38 bundles Dart 3.10. See the [version guide](https://github.com/open-feature/dart-sdk/blob/development/doc/sdk-version-support.md)
for later releases and the distinction between compatibility and runtime testing.

```yaml
dependencies:
  openfeature_dart_client_sdk: ^0.0.1 # x-release-please-version
```

Run `dart pub get`, or `flutter pub get` in a Flutter application.

## Use the client

```dart
import 'package:openfeature_dart_client_sdk/openfeature_dart_client_sdk.dart';

Future<void> main() async {
  final api = OpenFeatureAPI.instance;
  try {
    await api.setProviderAndWait(InMemoryProvider({'new-checkout': true}));
    await api.setEvaluationContextAndWait(
      EvaluationContext(targetingKey: 'user-123'),
    );
    final client = api.getClient('checkout');
    final newCheckout = client.getBooleanValue('new-checkout', false);
    final greeting = client.getStringValue('missing-greeting', 'Welcome');
    print('new-checkout=$newCheckout greeting=$greeting');
  } finally {
    await api.shutdown();
  }
}
```

The example prints `new-checkout=true greeting=Welcome`. The provider supplies
the boolean flag. The missing greeting uses the application's fallback.

In a Flutter app, initialize the provider once and await each user context
change before evaluating flags synchronously. The example shuts down at the
end of `main`. In an app, keep the SDK alive until the application owner is
finished with it.

## Implement a provider

Implement `FeatureProvider` with synchronous resolvers. A resolver must use
local state. It must not perform network, file, or platform-channel I/O.

Implement only the optional capabilities that the provider needs:

- `InitializableProvider` for asynchronous initialization.
- `ContextReconciliationProvider` for static-context changes.
- `ShutdownProvider` for resource cleanup.
- `ProviderEventSource` for provider lifecycle events.
- `DomainScopedProvider` when one provider instance supports one domain.
- `TrackingProvider` for non-blocking tracking.

An initializable or reconciling provider must also implement
`ProviderEventSource`. It must emit the terminal lifecycle event before its
method terminates. The SDK bounds lifecycle waits to 30 seconds by default so
a provider contract violation cannot indefinitely block context changes or
shutdown. Tests and isolated integrations may select a shorter timeout through
`createIsolatedOpenFeatureAPI(lifecycleTimeout: ...)`.

When initialization or context reconciliation times out, the SDK quarantines
and detaches that provider instance. Its underlying asynchronous work cannot be
cancelled safely, so applications must register a new provider instance rather
than retrying the timed-out one. Subscription cancellation and shutdown cleanup
are bounded by the same timeout.

A provider that implements `ContextReconciliationProvider` can have only one
active API/domain binding. Use a separate provider instance for each static
context. Providers that resolve entirely from the context passed to each
resolver and do not reconcile cached state may be shared across domains.

The server and client packages share the
[`open-feature/dart-sdk`](https://github.com/open-feature/dart-sdk) repository.
The repository rename preserves this package name, Dart imports, and independent
client releases.

## Scope

This package does not include an HTTP transport, an OFREP provider, a vendor
provider, persistent storage, or Flutter APIs.

## Validate the package archive

Run the repository staging command to create and validate the same isolated
client archive used by the publication workflow:

```text
dart tool/stage_client_package.dart --dry-run
```

See the
[client release procedure](https://github.com/open-feature/dart-sdk/blob/main/doc/client-sdk-release.md)
for non-beta release review and historical first-publication instructions.
