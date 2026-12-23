# Dart and Flutter SDK platform priorities

These proposals apply the [Dart and Flutter roadmap](https://github.com/flutter/flutter/blob/master/docs/roadmap/Roadmap.md)
and the [Flutter 3.50 release](https://flutter.dev/blog/whats-new-in-flutter-3-50)
to the OpenFeature Dart SDKs. Use the existing Dart minimum versions in the
package pubspecs and preserve the client static-context and server dynamic-context
models as specified by [OpenFeature](https://openfeature.dev/specification/sections/evaluation-context/).
Provider integrations should exercise the public APIs and stay in provider or
consumer code.

## Client priority: Flutter web runtime coverage

Flutter 3.50 expands Wasm support across browsers. Extend the existing
[platform acceptance work](client-platform-acceptance.md) with one minimal
Flutter app and the same provider-backed assertions on a JavaScript release
build and a Wasm release build. Start with Chrome, then add compatible Safari
and Firefox when the lane is reproducible. Record exact Flutter, Dart, browser,
SDK and provider versions, the resolved lockfile, and the backend that actually
ran. Exercise typed evaluation, context reconciliation, lifecycle events and
shutdown. Apply the [C13 decision](client-provider-validation.md) when v4 is available
and capture independent provider results separately from Flutter app runs.

## Server priority: AOT consumer smoke test

[PR #229](https://github.com/open-feature/dart-sdk/pull/229) exercises one
provider-neutral consumer in the Dart VM and as a compiled native executable.
The [Linux run](https://github.com/open-feature/dart-sdk/actions/runs/51267794871)
at PR head `92fc22ce` covered 64 concurrent contexts, defaults and bounded
shutdown. Review this evidence separately from release acceptance.
Record compiler and runtime versions and
retain the existing minimum-SDK, compatibility and requirement-indexed
[server evidence](server-conformance-evidence.md). Compare startup time and
memory only after semantic parity passes. See
[`dart compile exe`](https://dart.dev/tools/dart-compile#self-contained-executables-exe).

## Shared priority: comparable release evidence

Keep minimum and stable lanes for both SDK packages. Use the existing beta
lanes to detect toolchain regressions and use the existing evidence tools to
record compiler, platform, SDK, provider and harness versions. Report skipped
targets and classify each run as reference, controlled provider, or live
consumer evidence. Record the resolved v4 commit with the published SDK version
when rerunning the contract. A new required CI lane needs agreement on scope and a
reproducible passing baseline.

[Primary constructors](https://dart.dev/resources/language/evolution#dart-313)
arrived in Dart 3.13. Adopt newer syntax or augmentation tooling in package
source only when it fits the supported Dart versions. Direct native interoperability can be considered in
provider adapters or Flutter example apps with a demonstrated platform need.
The core packages should remain vendor-neutral and usable from Dart without
Flutter.
