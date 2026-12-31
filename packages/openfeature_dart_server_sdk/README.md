<!-- markdownlint-disable MD033 -->
**Release status:** The server SDK has regular, non-beta releases on
[pub.dev](https://pub.dev/packages/openfeature_dart_server_sdk). It remains
pre-1.0; these releases do not establish a 1.0 API compatibility commitment.

For typed provider event registration, late-handler behavior and compatibility
with existing streams, see [the event migration guide](doc/events-migration.md).
For reusable cleanup and experimental isolated API instances, see
[shutdown and isolation](doc/shutdown-and-isolation.md).
For experimental tracking and request context carriers, see
[tracking and transactions](doc/tracking-and-transactions.md).
For opt-in diagnostics that preserve application logger configuration, see
[application-owned logging](doc/application-logging.md).
Candidate requirement evidence and release gates are documented in the
[conformance report guide](https://github.com/open-feature/dart-sdk/blob/development/doc/server-conformance-evidence.md).
The candidate report does not declare full v0.9 conformance.

<!-- x-hide-in-docs-start -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/open-feature/community/0e23508c163a6a1ac8c0ced3e4bd78faafe627c7/assets/logo/horizontal/white/openfeature-horizontal-white.svg" />
    <img align="center" alt="OpenFeature Logo" src="https://raw.githubusercontent.com/open-feature/community/0e23508c163a6a1ac8c0ced3e4bd78faafe627c7/assets/logo/horizontal/black/openfeature-horizontal-black.svg" />
  </picture>
</p>

<h2 align="center">OpenFeature Dart Server SDK</h2>

New application code should use the required-default `get*Value` and
`get*EvaluationDetails` methods. Existing `get*Flag` and `get*Details` calls
remain supported during migration. See the
[evaluation defaults migration guide](doc/evaluation-defaults-migration.md).
This is an incremental v0.9 improvement, not a full conformance claim.

<!-- x-hide-in-docs-end -->

New providers can implement a minimal resolver contract and opt into lifecycle,
hooks and tracking. See the [provider migration guide](doc/provider-capabilities-migration.md)
for the additive API and legacy lifecycle policy.

Evaluation options now carry invocation hooks and immutable hints. See the
[hooks migration guide](doc/hooks-migration.md) for typed stage callbacks,
registration order and the compatibility decision for legacy priorities.

<p align="center" class="github-badges">
  <a href="https://github.com/open-feature/spec/releases/tag/v0.8.0">
    <img alt="Specification" src="https://img.shields.io/static/v1?label=specification&message=v0.8.0&color=yellow&style=for-the-badge" />
  </a>
  <!-- x-release-please-start-version -->
  <a href="https://github.com/open-feature/dart-sdk/releases/tag/v0.1.0">
    <img alt="Release" src="https://img.shields.io/static/v1?label=release&message=v0.1.0&color=blue&style=for-the-badge" />
  </a>
  <!-- x-release-please-end -->
  <a href="https://dart.dev/">
    <img alt="Built with Dart" src="https://img.shields.io/badge/Built%20with-Dart-blue.svg?style=for-the-badge" />
  </a>

  <br/>

  <a href="https://pub.dev/packages/openfeature_dart_server_sdk">
    <img alt="Pub Version" src="https://img.shields.io/pub/v/openfeature_dart_server_sdk.svg?style=for-the-badge" />
  </a>
  <a href="https://openfeature.dev/docs/reference/intro">
    <img alt="API Reference" src="https://img.shields.io/badge/API-reference-blue.svg?style=for-the-badge" />
  </a>
  <a href="https://codecov.io/gh/open-feature/dart-sdk">
    <img alt="Code Coverage" src="https://codecov.io/gh/open-feature/dart-sdk/branch/main/graph/badge.svg?token=FZ17BHNSU5" />
  </a>
  <a href="https://github.com/open-feature/dart-sdk/actions/workflows/validation-workflow.yml">
    <img alt="GitHub CI Status" src="https://github.com/open-feature/dart-sdk/actions/workflows/validation-workflow.yml/badge.svg?style=for-the-badge" />
  </a>
</p>
<!-- x-hide-in-docs-start -->

[OpenFeature](https://openfeature.dev) is an open specification that provides a
vendor-agnostic, community-driven API for feature flagging that works with your
favorite feature flag management tool.

<!-- x-hide-in-docs-end -->

Immutable evaluation contexts are available as an explicit opt-in. Legacy context
APIs retain their existing value and collection behavior. See the
[context migration guide](https://github.com/open-feature/dart-sdk/blob/main/packages/openfeature_dart_server_sdk/doc/evaluation-context-migration.md)
for snapshot semantics and the remaining conformance scope.

## Repository source and client SDK

This server package now lives at
`packages/openfeature_dart_server_sdk` in the source repository. Pub.dev
dependencies and `package:openfeature_dart_server_sdk/...` imports are
unchanged. Git dependencies that previously resolved the package from the
repository root must add:

```yaml
path: packages/openfeature_dart_server_sdk
```

The same repository also contains a separate pure-Dart client SDK for
Dart VM, Dart web, and Flutter consumers. The two packages remain independently
versioned and published.

- See the
  [client package](https://github.com/open-feature/dart-sdk/tree/main/packages/openfeature_dart_client_sdk).
- Read the
  [client SDK architecture](https://github.com/open-feature/dart-sdk/blob/main/doc/client-sdk-architecture.md).
- Review the
  [client SDK conformance matrix](https://github.com/open-feature/dart-sdk/blob/main/doc/client-sdk-conformance-matrix.md).
- Read the
  [client release procedure](https://github.com/open-feature/dart-sdk/blob/main/doc/client-sdk-release.md).
- Follow [issue #117](https://github.com/open-feature/dart-sdk/issues/117)
  for implementation progress.

## Quick start

### Requirements

Use the [latest stable Dart SDK](https://dart.dev/get-dart/archive) for new
services. The package requires `^3.12.2`. Keep an existing service on a
compatible release while you test the upgrade. See the
[version guide](https://github.com/open-feature/dart-sdk/blob/development/doc/sdk-version-support.md)
for migration planning.

### Install

<!-- x-release-please-start-version -->

```yaml
dependencies:
  openfeature_dart_server_sdk: ^0.1.0
```

<!-- x-release-please-end -->

### Then run

```text
dart pub get
```

### Usage

Import `client.dart` to make the `RequiredDefaultEvaluation` extension
available. Pass the request context on each evaluation.

```dart
import 'package:openfeature_dart_server_sdk/client.dart';
import 'package:openfeature_dart_server_sdk/evaluation_context.dart';
import 'package:openfeature_dart_server_sdk/feature_provider.dart';
import 'package:openfeature_dart_server_sdk/open_feature_api.dart';

Future<void> main() async {
  final api = OpenFeatureAPI();
  try {
    await api.setProviderAndWait(InMemoryProvider({'new-checkout': true}));
    final client = api.getClient('checkout');
    final context = EvaluationContext.immutable(targetingKey: 'user-123');
    final newCheckout = await client.getBooleanValue(
      'new-checkout',
      defaultValue: false,
      context: context,
    );
    final greeting = await client.getStringValue(
      'missing-greeting',
      defaultValue: 'Welcome',
      context: context,
    );
    print('new-checkout=$newCheckout greeting=$greeting');
  } finally {
    await api.dispose();
  }
}
```

The example prints `new-checkout=true greeting=Welcome`. The provider supplies
the boolean flag. The missing greeting uses the application's fallback.
Version 0.1.0 can also log a warning for that intentionally missing flag.
In a service, dispose the API at application shutdown, after requests finish.

### API reference

See
[pub.dev/documentation/openfeature_dart_server_sdk/latest](https://pub.dev/documentation/openfeature_dart_server_sdk/latest/)
for the complete API documentation.

## Features

| Status | Feature | Description |
| ------ | ------- | ----------- |
| ✅ | [Providers](#providers) | Integrate with a commercial, open source, or in-house feature management tool. |
| ✅ | [Targeting](#targeting) | Contextually-aware flag evaluation using [evaluation context](https://openfeature.dev/docs/reference/concepts/evaluation-context). |
| ✅ | [Hooks](#hooks) | Add functionality to various stages of the flag evaluation life-cycle. |
| ✅ | [Tracking](#tracking) | Associate user actions with feature flag evaluations for experimentation. |
| ✅ | [Logging](#logging) | Integrate with popular logging packages. |
| ✅ | [Domains](#domains) | Logically bind clients with providers. |
| ⚠️ | [Multi-Provider](#multi-provider-experimental) | Compose multiple providers behind one SDK-level provider with a selection strategy. |
| ✅ | [Eventing](#eventing) | React to state changes in the provider or flag management system. |
| ✅ | [Shutdown](#shutdown) | Gracefully clean up a provider during application shutdown. |
| ✅ | [Transaction Context Propagation](#transaction-context-propagation) | Scope an [evaluation context](https://openfeature.dev/docs/reference/concepts/evaluation-context) to an asynchronous request. |
| ✅ | [Extending](#extending) | Extend OpenFeature with custom providers and hooks. |

<sub>Implemented: ✅ | Experimental: ⚠️ | Not implemented yet: ❌</sub>

### Providers

[Providers](https://openfeature.dev/docs/reference/concepts/provider) are an
abstraction between a flag management system and the OpenFeature SDK. See the
[available providers](https://openfeature.dev/ecosystem?instant_search%5BrefinementList%5D%5Btype%5D%5B0%5D=Provider&instant_search%5BrefinementList%5D%5BallTechnologies%5D%5B0%5D=Dart)
for a complete list. If the provider you need does not
exist yet, see [Develop a provider](#develop-a-provider).

```dart
final api = OpenFeatureAPI();
await api.setProviderAndWait(InMemoryProvider({'new-checkout': true}));
```

### Targeting

Sometimes the value of a flag must consider dynamic criteria about the
application or user, such as location, IP, or organization. In OpenFeature this
is called
[targeting](https://openfeature.dev/specification/glossary#targeting). If your
flag management system supports targeting, you can provide the input data using
the
[evaluation context](https://openfeature.dev/docs/reference/concepts/evaluation-context).

```dart
final api = OpenFeatureAPI();
api.setEvaluationContext(
  EvaluationContext.immutable(attributes: {
    'region': 'us-east-1-iah-1a',
  }),
);

final client = FeatureClient(
  metadata: ClientMetadata(name: 'my-app'),
  hookManager: HookManager(),
  defaultContext: EvaluationContext.immutable(
    attributes: {
      'version': '1.4.6',
    },
  ),
  provider: api.provider,
);

final result = await client.getBooleanFlag(
  'feature-flag',
  defaultValue: false,
  context: EvaluationContext.immutable(
    attributes: {
      'user': 'user-123',
      'company': 'Initech',
    },
  ),
);
```

### Hooks

[Hooks](https://openfeature.dev/docs/reference/concepts/hooks) allow custom
logic to be added at well-defined points of the flag evaluation life-cycle. See
the [available hooks](https://openfeature.dev/ecosystem/?instant_search%5BrefinementList%5D%5Btype%5D%5B0%5D=Hook&instant_search%5BrefinementList%5D%5Btechnology%5D%5B0%5D=Dart)
for a complete list.

Hooks can run globally, on one client, or for one evaluation. For example,
to audit a single call, import `hooks.dart` alongside the quick start imports
and use the existing client.

```dart
final audit = EvaluationHook(
  metadata: const HookMetadata(name: 'audit'),
  after: (context, details, hints) {
    print(context.flagKey);
  },
);
await client.getBooleanValue(
  'new-checkout',
  defaultValue: false,
  options: EvaluationOptions(hooks: [audit]),
);
```

See the [runnable hook example](example/hook_options_example.dart) for
invocation hints and cleanup.

Before hooks may return context updates. Any returned attributes are merged into
the evaluation context before the provider is called.

### Tracking

The
[tracking API](https://openfeature.dev/specification/sections/tracking/)
allows you to associate user actions with feature flag evaluations. This is
useful for experimentation and downstream analytics.

```dart
import 'package:openfeature_dart_server_sdk/evaluation_context.dart';
import 'package:openfeature_dart_server_sdk/feature_provider.dart';
import 'package:openfeature_dart_server_sdk/open_feature_api.dart';

final api = OpenFeatureAPI();
final client = api.getClient('my-app');

await client.track(
  'checkout-completed',
  context: EvaluationContext.immutable(
    attributes: {
      'user': 'user-123',
    },
  ),
  trackingDetails: const TrackingEventDetails(
    value: 99.99,
    attributes: {'currency': 'USD'},
  ),
);
```

Note that some providers may not support tracking. Check the provider
documentation for details.

### Logging

In accordance with the OpenFeature specification, the SDK does not generally log
messages during flag evaluation.

The SDK uses the [package:logging](https://pub.dev/packages/logging) structured
logging API internally. You can configure log levels and listeners to capture
SDK output for troubleshooting and debugging.

For lifecycle-level logging, use the built-in `LoggingHook` or
`OpenTelemetryHook`. `LoggingHook` redacts evaluation-context values by default
and only emits context keys unless `includeContext: true` is set explicitly.

### Domains

Clients can be assigned to a domain. A domain is a logical identifier that can
be used to associate clients with a particular provider. If a domain has no
associated provider, the default provider is used.

```dart
import 'package:openfeature_dart_server_sdk/feature_provider.dart';
import 'package:openfeature_dart_server_sdk/open_feature_api.dart';

final api = OpenFeatureAPI();

await api.setProviderAndWait(InMemoryProvider({'default-flag': true}));

final cacheProviderId = await api.registerProviderAndWait(
  InMemoryProvider({'cached-flag': true}),
);
await api.bindClientToProviderAndWait('cache-domain', cacheProviderId);

final defaultClient = api.getClient('default-client');
await defaultClient.getBooleanFlag('default-flag', defaultValue: false);

final cacheClient = api.getClient('cache-client', domain: 'cache-domain');
await cacheClient.getBooleanFlag('cached-flag', defaultValue: false);
```

### Multi-Provider (experimental)

OpenFeature treats Multi-Provider as an SDK-level utility rather than behavior
owned by any one provider. It is useful for migrations and fallback
compositions where one client should consult more than one underlying provider.

This SDK includes an experimental `MultiProvider` implementation with a default
`FirstMatchStrategy`. Providers are evaluated in order. A `FLAG_NOT_FOUND`
result is treated as a miss and evaluation continues with the next provider.
Initialization and connection fan out across all configured providers, and
tracking is treated as best-effort fan-out.

```dart
import 'package:openfeature_dart_server_sdk/feature_provider.dart';
import 'package:openfeature_dart_server_sdk/multi_provider.dart';
import 'package:openfeature_dart_server_sdk/open_feature_api.dart';

final api = OpenFeatureAPI();
final multiProvider = MultiProvider([
  InMemoryProvider({'new-feature': true}),
  InMemoryProvider({'fallback-feature': true}),
]);

await api.setProviderAndWait(multiProvider);

final client = api.getClient('my-app');
final enabled = await client.getBooleanFlag(
  'new-feature',
  defaultValue: false,
);
```

Treat the current Multi-Provider surface as experimental until the strategy API
and documentation settle further.

### Eventing

Events allow you to react to state changes in the provider or underlying flag
management system, such as flag definition changes, provider readiness, or error
conditions. Initialization events (`PROVIDER_READY` on success,
`PROVIDER_ERROR` on failure) are dispatched for every provider. Some providers
support additional events such as `PROVIDER_CONFIGURATION_CHANGED`.

```dart
import 'package:openfeature_dart_server_sdk/open_feature_api.dart';
import 'package:openfeature_dart_server_sdk/open_feature_event.dart';

final api = OpenFeatureAPI();

api.events.listen((event) {
  if (event.type == OpenFeatureEventType.PROVIDER_CONFIGURATION_CHANGED) {
    print('Provider configuration changed: ${event.message}');
  }
});
```

For client-scoped events, add this import to the [Usage example](#usage).

```dart
import 'package:openfeature_dart_server_sdk/open_feature_event.dart';
```

Inside the `try` block, use the existing client and keep the same callback
reference for removal. The client follows its provider binding.

```dart
void onError(OpenFeatureEvent event) {
  print(event.errorCode);
}

client.addEventHandler(OpenFeatureEventType.PROVIDER_ERROR, onError);
// Remove the handler when the subscriber is finished.
client.removeEventHandler(OpenFeatureEventType.PROVIDER_ERROR, onError);
```

See [typed provider events](doc/events-migration.md) for migration from the
legacy event APIs. Use a hook for per-evaluation diagnostics.

### Shutdown

The OpenFeature API provides mechanisms to perform cleanup of registered
providers. This should only be called when your application is shutting down.

```dart
import 'package:openfeature_dart_server_sdk/open_feature_api.dart';
import 'package:openfeature_dart_server_sdk/shutdown_manager.dart';

final api = OpenFeatureAPI();

final shutdownManager = ShutdownManager();
shutdownManager.registerHook(
  ShutdownHook(
    name: 'provider-cleanup',
    phase: ShutdownPhase.PROVIDER_SHUTDOWN,
    execute: () async {
      await api.dispose();
    },
  ),
);

await shutdownManager.shutdown();
```

### Transaction Context Propagation

Keep request data inside `withContext` so concurrent requests do not share
a user's attributes. Using the API and client from the quick start, evaluate
within the callback instead of changing global context.

```dart
await api.transactionContextManager.withContext(
  'request-123',
  {'user': 'user-123'},
  () async {
    final enabled = await client.getBooleanValue(
      'new-checkout',
      defaultValue: false,
    );
    print(enabled);
  },
);
```

## Extending

### Develop a provider

To develop a provider, create a new project and include the OpenFeature SDK as
a dependency. This can live in a new repository or in the existing
[contrib repository](https://github.com/open-feature/dart-server-sdk-contrib).

```dart
import 'package:openfeature_dart_server_sdk/feature_provider.dart';

class MyCustomProvider implements FeatureProvider {
  @override
  String get name => 'MyCustomProvider';

  @override
  ProviderMetadata get metadata => ProviderMetadata(name: name);

  @override
  ProviderState get state => ProviderState.READY;

  @override
  ProviderConfig get config => ProviderConfig();

  @override
  Future<void> initialize([Map<String, dynamic>? config]) async {}

  @override
  Future<void> connect() async {}

  @override
  Future<void> shutdown() async {}

  @override
  Future<void> track(
    String trackingEventName, {
    Map<String, dynamic>? evaluationContext,
    TrackingEventDetails? trackingDetails,
  }) async {}

  @override
  Future<FlagEvaluationResult<bool>> getBooleanFlag(
    String flagKey,
    bool defaultValue, {
    Map<String, dynamic>? context,
  }) async {
    return FlagEvaluationResult(
      flagKey: flagKey,
      value: true,
      evaluatedAt: DateTime.now(),
      evaluatorId: name,
    );
  }

  @override
  Future<FlagEvaluationResult<String>> getStringFlag(
    String flagKey,
    String defaultValue, {
    Map<String, dynamic>? context,
  }) async {
    return FlagEvaluationResult(
      flagKey: flagKey,
      value: 'value',
      evaluatedAt: DateTime.now(),
      evaluatorId: name,
    );
  }

  @override
  Future<FlagEvaluationResult<int>> getIntegerFlag(
    String flagKey,
    int defaultValue, {
    Map<String, dynamic>? context,
  }) async {
    return FlagEvaluationResult(
      flagKey: flagKey,
      value: 42,
      evaluatedAt: DateTime.now(),
      evaluatorId: name,
    );
  }

  @override
  Future<FlagEvaluationResult<double>> getDoubleFlag(
    String flagKey,
    double defaultValue, {
    Map<String, dynamic>? context,
  }) async {
    return FlagEvaluationResult(
      flagKey: flagKey,
      value: 3.14,
      evaluatedAt: DateTime.now(),
      evaluatorId: name,
    );
  }

  @override
  Future<FlagEvaluationResult<Map<String, dynamic>>> getObjectFlag(
    String flagKey,
    Map<String, dynamic> defaultValue, {
    Map<String, dynamic>? context,
  }) async {
    return FlagEvaluationResult(
      flagKey: flagKey,
      value: {'key': 'value'},
      evaluatedAt: DateTime.now(),
      evaluatorId: name,
    );
  }
}
```

> Built a new provider?
> [Let us know](https://github.com/open-feature/openfeature.dev/issues/new?assignees=&labels=provider&projects=&template=document-provider.yaml&title=%5BProvider%5D%3A+)
> so we can add it to the docs.

### Develop a hook

To develop a hook, create a new project and include the OpenFeature SDK as a
dependency. This can live in a new repository or in the existing
[contrib repository](https://github.com/open-feature/dart-server-sdk-contrib).
Implement your own hook by using the hook interfaces exported by the SDK.

```dart
import 'package:openfeature_dart_server_sdk/hooks.dart';

class MyCustomHook extends BaseHook {
  MyCustomHook()
    : super(metadata: HookMetadata(name: 'MyCustomHook'));

  @override
  Future<Map<String, dynamic>?> before(HookContext context) async {
    print('Before evaluating flag: ${context.flagKey}');
    return {
      'requestSource': 'my-hook',
    };
  }

  @override
  Future<void> after(HookContext context) async {
    print('After evaluating flag: ${context.flagKey}, result: ${context.result}');
  }

  @override
  Future<void> error(HookContext context) async {
    print('Error evaluating flag: ${context.flagKey}, error: ${context.error}');
  }

  @override
  Future<void> finally_(
    HookContext context,
    EvaluationDetails? evaluationDetails, [
    HookHints? hints,
  ]) async {
    print('Finished evaluating flag: ${context.flagKey}');
  }
}
```

> Built a new hook?
> [Let us know](https://github.com/open-feature/openfeature.dev/issues/new?assignees=&labels=hook&projects=&template=document-hook.yaml&title=%5BHook%5D%3A+)
> so we can add it to the docs.

## Testing

Use the `InMemoryProvider` to set flags for the scope of a test. Use
`OpenFeatureAPI.resetInstance()` in `tearDown` to clean up between tests.

```dart
import 'package:openfeature_dart_server_sdk/feature_provider.dart';
import 'package:openfeature_dart_server_sdk/open_feature_api.dart';
import 'package:test/test.dart';

void main() {
  late OpenFeatureAPI api;
  late InMemoryProvider testProvider;

  setUp(() async {
    api = OpenFeatureAPI();
    testProvider = InMemoryProvider({
      'test-flag': true,
      'string-flag': 'test-value',
    });
    await api.setProviderAndWait(testProvider);
  });

  tearDown(() async {
    await OpenFeatureAPI.resetInstance();
  });

  test('evaluates boolean flag correctly', () async {
    final client = api.getClient('test-client');
    final result = await client.getBooleanFlag(
      'test-flag',
      defaultValue: false,
    );
    expect(result, isTrue);
  });

  test('evaluates string flag correctly', () async {
    final client = api.getClient('test-client');
    final result = await client.getStringFlag(
      'string-flag',
      defaultValue: 'default',
    );
    expect(result, equals('test-value'));
  });
}
```

<!-- x-hide-in-docs-start -->

## Support the project

- Give this repo a star.
- Follow us on social media:
  - Twitter: [@openfeature](https://twitter.com/openfeature)
  - LinkedIn: [OpenFeature](https://www.linkedin.com/company/openfeature/)
- Join us on [Slack](https://cloud-native.slack.com/archives/C0344AANLA1)
- For more, check out our
  [community page](https://openfeature.dev/community/)

## Contributing

Interested in contributing? Take a look at the
[CONTRIBUTING](https://github.com/open-feature/dart-sdk/blob/main/CONTRIBUTING.md)
guide.

### Thanks to everyone that has already contributed

<a href="https://github.com/open-feature/dart-sdk/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=open-feature/dart-sdk" alt="Pictures of the folks who have contributed to the project" />
</a>

Made with [contrib.rocks](https://contrib.rocks).

<!-- x-hide-in-docs-end -->
