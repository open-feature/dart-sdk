# Server v0.9 candidate evidence and release review

This report is evidence for #165, not a conformance declaration. The normative
inventory is pinned to OpenFeature specification v0.9.0 commit
`d5b0a734d8cb9b42bf89be2a97c627f58208e811`. It includes 145 entries across six
sections, including the normative MAY headed `Condition 2.7.1` upstream.

From the repository root, with Dart and Python 3 installed:

```sh
cd packages/openfeature_dart_server_sdk
dart pub get
cd ../..
python3 -m unittest discover -s tool -p test_server_conformance.py
python3 tool/server_conformance.py
python3 tool/server_compatibility.py
python3 -m unittest discover -s tool -p test_server_aot_smoke.py
python3 tool/server_aot_smoke.py
```

`build/server-conformance/report.json` records the actual checkout commit/tree,
Dart version, dirty state, specification commit/checksums, every mapped test name
and result, proposed exceptions, and release gates. The Markdown companion is a
compact review index. CI uploads both reports, the raw Dart JSON test stream and
legacy consumer logs. In PR workflows the tested checkout may be GitHub's merge
commit; the source PR head is recorded separately. Never substitute the PR head
for the tested commit when citing evidence.

The reporter downloads the six files by immutable commit, verifies their SHA256
checksums and checks the inventory for missing/extra identifiers. For offline
reproduction, `--spec-dir PATH` accepts previously downloaded files only if all
checksums match. It then runs the server tests freshly. Skipped, unfinished,
failed or unmatched tests cannot become passing evidence. A report with broken
test evidence fails CI. Review and provider gates remain visible when CI passes;
`--require-release-ready` also fails while any release gate remains unresolved.

## What must still be reviewed

The exact disposition counts come from the checked-out
`conformance/server-v0.9.0.json` and its generated report. Review corrections and
quiet-logging changes may land independently; use the report for that exact
commit rather than copying a fixed total between candidates.

| Disposition | Evidence boundary |
| --- | --- |
| evidence | Mapped tests; each semantic decision is recorded separately |
| not_applicable | Paradigm/callback applicability decisions, with requirement IDs in the inventory |
| rationale | Language/paradigm rationale, with explicit maintainer decision provenance |
| deviation | Actual pending SHOULD interpretations/compatibility behavior; not passing fixture substitutes |

Brian accepted 17 non-test dispositions on October 7; their decision links are recorded in the inventory. Remaining test mappings and deviations still require review. Requirement 2.8.4 applies only when a provider defines
the optional callback in 2.6.1; that callback is neither implemented nor
called by this dynamic-context SDK. It is not a blanket provider exemption.

The mappings in `conformance/server-v0.9.0.json` are proposals. A passing selected
test establishes that behavior in that fixture; it does not prove semantic
completeness for every requirement. Maintainers must inspect each mapping,
including the proposed static-context exceptions and the quiet client-logging
mapping. Any unmet applicable MUST blocks the release.

Provider-specific requirements need evidence from the provider implementation.
Core fixtures establish SDK dispatch/lifecycle behavior; they do not certify
every vendor provider. Validate an external provider in its canonical repository
against the exact candidate, including lifecycle, event/hook and tracking
integration. Local dependency overrides or a passing consumer build alone do
not establish deployed or live service acceptance.

IntelliToggle is the named external server-provider candidate in its
[canonical repository](https://gitlab.com/dartapps/apps/intellitoggle/openfeature-provider-intellitoggle).
Existing green provider CI is not yet the requirement-level receipt: identify
the exact server job, resolved SDK version/commit and lifecycle, events, hooks
and tracking coverage before accepting this gate. The client v2 receipts do not
substitute for server integration coverage.

Context scope (#159), shutdown ownership/deadline documentation (#163) and the
shipped `0.0.26` numeric widening/migration notes (#164) have been accepted and
closed. The latest merged documentation baseline is `4fd0ecf9d6cdf29e330a344b1cd1aea48bc35bf3`;
its server evidence run contains 407 passing tests. These implementation slices
do not resolve the remaining semantic, provider or future conformance-release
gates. The reporter records the exact candidate under review.

### Application-owned logging (1.4.11)

The SDK does not change the root logger level or install a process-wide printer.
Singleton and isolated APIs both preserve application logging configuration.
Evaluation and tracking do not emit per-call log records; defaults, evaluation
details and error hooks retain their existing behavior. Applications can opt into
`LoggingHook` and choose its logger callback. Lifecycle/configuration log records
remain available to application-installed listeners.

`quiet_logging_test.dart` verifies unchanged root WARNING level, suppressed
application FINE records, no default printing, quiet evaluation/tracking errors,
continued application warning delivery and opt-in LoggingHook diagnostics.
The previous default-on SHOULD NOT deviation is replaced by mapped test evidence;
Brian [accepted the 1.4.11 fix in his #211 review](https://github.com/open-feature/dart-sdk/pull/211#pullrequestreview-5446254851).
#212 records that approval; the remaining semantic dispositions are separate.

### Accepted legacy API decisions for 0.1.x

| Legacy surface | Accepted 0.1.x decision | Later change gate |
| --- | --- | --- |
| Positional context constructors and legacy reserved-key behavior | Keep; canonical named form remains additive | #213 implements the #195 analyzer warnings and migration guidance; breaking removal requires a separate reviewed release after the warnings have shipped; no removal version chosen |
| `Hook` / `BaseHook` mutability and stages | Keep; use opt-in `EvaluationHook` for the new contract | Review migration and a breaking version before removal |
| Legacy provider event streams and grace behavior | Keep alongside typed events | Review event migration before any breaking removal |
| Legacy provider members | Keep; optional capability interfaces remain additive | Review migration before any breaking removal |

Brian accepted all four keep rows in #165 on October 7. The legacy event-stream
row also preserves synthesized READY/ERROR, the one-second grace and the SDK-only
setGlobalContext/setEvaluationContext PROVIDER_CONTEXT_CHANGED notification as compatibility behavior outside
the v0.9 provider-event claim; removing them requires the same reviewed migration gate.
#213 also documents that both context setters preserve this event behavior.
#214 implements the reviewed #196 public `providerShutdownTimeout` configuration.
Both changes are integrated into development and await the next main promotion
and package release; the currently published server remains `0.1.0`.

## Migration and consumer evidence

The identical legacy consumer fixture runs against published server `0.0.25`,
published `0.0.26` (a retained compatibility baseline), and the candidate. Retaining
`0.0.25` also checks the pre-numeric-widening API. It analyzes and executes old package imports, provider setup,
positional contexts, asynchronous evaluation/details, legacy transactions and
tracking, and checks the resolved dependency graph for Flutter dependencies.
This is a scoped compatibility fixture, not proof that every old program builds.
In particular, direct assignment of tracking `value` to `double?` requires the
documented conversion after the property becomes `num?`.

The package retains its name and import identity. Migration guides:

- [Required defaults](../packages/openfeature_dart_server_sdk/doc/evaluation-defaults-migration.md)
- [Canonical context and legacy values](../packages/openfeature_dart_server_sdk/doc/evaluation-context-migration.md)
- [Optional provider capabilities](../packages/openfeature_dart_server_sdk/doc/provider-capabilities-migration.md)
- [Hook stages/options and compatibility](../packages/openfeature_dart_server_sdk/doc/hooks-migration.md)
- [Typed events and legacy streams](../packages/openfeature_dart_server_sdk/doc/events-migration.md)
- [Shutdown and isolated APIs](../packages/openfeature_dart_server_sdk/doc/shutdown-and-isolation.md)
- [Tracking numeric migration and transaction carriers](../packages/openfeature_dart_server_sdk/doc/tracking-and-transactions.md)

`createClient({String? domain})` adds optional-domain creation while preserving
the legacy `getClient(name, domain: ...)`. Creation remains safe after permanent
disposal; such clients return application defaults. Evaluation details report
the requested flag key even if the provider uses an internal alias. Those gaps
are covered by `conformance_completion_test.dart`.

## VM and AOT consumer smoke test

`tool/server_aot_smoke.py` builds one provider-neutral consumer
(`test/fixtures/server_aot_consumer.dart.txt`) against this checkout. It
analyzes the consumer, runs it with `dart run`, compiles it with
`dart compile exe` and runs the executable. Each run must report every
expected check exactly once and pass it, and both runs must report identical
results:

- typed boolean, string, integer, double and object evaluations;
- application defaults for missing flags, type mismatches and plain values;
- 64 concurrent requests that each wait before evaluating and still see only
  their own transaction context, with no context leaking outside a request,
  and invocation context taking precedence;
- provider errors: a typed `ProviderException`, an unexpected error, an
  error result, and a provider's own deadline expiring;
- clean shutdown: the provider is shut down exactly once, later evaluations
  return defaults, a provider whose shutdown never completes fails with the
  `GENERAL` error for the configured 200 ms `providerShutdownTimeout`, and
  `dispose` completes.

The consumer must also exit by itself after shutdown. CI runs this on Linux.
`build/server-conformance/aot-smoke/aot-smoke.json` records the tested commit,
the PR head, the Dart version, the platform and both results, with one log per
step. A step that times out keeps its partial output and stderr in its log, and
the report is still written. Startup time and memory are not compared yet; they
are meaningful only once semantic parity holds.

## October 7 remaining provider evidence

Canonical final-pair S01–S05 receipts must name published server SDK 0.1.0 and
IntelliToggle server provider 0.0.15. Older 0.0.26/candidate receipts remain
historical. Brian accepts controlled HTTP for this criterion; three skipped
live-credential tests do not block it. Attach raw receipt JSON publicly after
review rather than requiring reviewers to access private GitLab job artifacts.

Server 2.5.2 now maps to the stock InMemoryProvider shutdown/reinitialization
regression: shutdown restores NOT_READY and reinitialization returns READY.
The new evidence retains pending review and does not certify independent providers. Adapter
shutdown deduplication does not establish provider-owned idempotence. Direct
capability cleanup, spontaneous READY/STALE/READY and pre-return error-handler
regressions narrow the other mappings but do not certify all vendors.

Maintainer decisions: https://github.com/open-feature/dart-sdk/issues/165#issuecomment-6040671258
