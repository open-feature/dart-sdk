# Client provider validation and stable-release evidence

Issue #166 now has a [versioned shared harness](../conformance/client_provider_contract/README.md)
with thirteen scenarios and a reproducible receipt command. Its SDK reference passes
on Dart VM and Chrome, which validates the harness.
[Datadog's canonical provider run](https://github.com/open-feature/dart-sdk/issues/166#issuecomment-7755108206)
used `datadog_flags` 1.2.0, published client SDK 0.0.1 and controlled HTTP.
It reports 14/14 on contract v2 and 13/14 on v3 on Dart VM, Chrome JavaScript,
and Chrome WebAssembly. The totals include one Datadog-specific test. The v3
failure is C13 at harness revision `317785f`: after a failed refresh with cached
flags, the provider emits ERROR then STALE and v3 expects ERROR alone.

For Flutter apps, the [datadog_flags_flutter 1.2.0 manifest](https://pub.dev/api/packages/datadog_flags_flutter/versions/1.2.0)
requires Flutter 3.38.0 or later, Dart `>=3.10.0 <4.0.0` and client SDK
`^0.0.1`. Check the [bundled Dart version](sdk-version-support.md) and the
resolved dependency graph. The Dart contract results above do not establish
Flutter app coverage.

The [C13 decision](https://github.com/open-feature/dart-sdk/issues/166#issuecomment-7981313064)
changes this expectation for the planned v4 contract. When a refresh fails
but cached flags remain usable, expect one `STALE` event with a nonempty
message and an optional error code. Verify the cached value directly, then
expect `READY` after a successful refresh. Failed initialization without a
cache and failed identity changes still require `ERROR`. Never serve flags
from the previous identity after a failed switch.

The checked-in harness is still v3. Once v4 merges and the
`client-provider-contract-v4` tag exists, pin both independent providers to
that tag and record its resolved commit. Keep older results under their
original contract versions.

The existing SDK suites remain required: `client_sdk_test.dart` covers typed
resolution/static context; `event_handlers_test.dart` covers routing/state
ordering; `race_safety_test.dart` covers serialized replacement/reconciliation;
`promotion_readiness_test.dart` covers lifecycle timeouts, quarantine, ownership
and rollback. The shared contract makes provider results comparable without
moving vendor transport into core. Contract v2 added direct repeated shutdown,
uninitialized evaluation state, optional reinitialization, and direct provider
event assertions (C11–C13). Contract v3 hardens C11–C13 with concurrent/never-initialized shutdown, a non-vacuous C12 guard and failure code/message assertions. Keep v3 results as a baseline for the v4 reruns.

| Release input | Required evidence | Current decision |
| --- | --- | --- |
| SDK reference | All thirteen cases on VM and real Chrome | Harness validation only |
| IntelliToggle | Canonical provider adapter, exact SDK/provider receipts, transport scenarios | [Canonical pipeline 2883187502](https://gitlab.com/dartapps/apps/intellitoggle/openfeature-provider-intellitoggle/-/pipelines/2883187502) and both child pipelines passed at provider `1d8949bb0e565aea81eaad88b363d9ef1a268824`. [VM job 16741495021](https://gitlab.com/dartapps/apps/intellitoggle/openfeature-provider-intellitoggle/-/jobs/16741495021) and [Chrome job 16741495022](https://gitlab.com/dartapps/apps/intellitoggle/openfeature-provider-intellitoggle/-/jobs/16741495022) each pass C01–C13 against clean SDK/harness `21539eb46b932c234c8daa3d4d080c3e5d703514`, Dart 3.13.4. Controlled HTTP fixture; maintainer acceptance remains required |
| Second independent provider | Same contract and independently maintained canonical implementation | Datadog reported a canonical controlled-HTTP run on VM and both Chrome compilers. The v3 C13 mismatch is documented above. The v4 rerun is pending. Live transport and Flutter runtime acceptance require separate evidence |
| Dart/Flutter/platform consumers | Exact SDK/provider/framework versions, resolved dependencies, web build/runtime and native device records | Use the [shared platform checklist](client-platform-acceptance.md); no native mobile claim from Chrome |
| Static-context requirements | Each applicable v0.9 MUST mapped and reviewed; SHOULD deviations explained | [Executable inventory](client-conformance-evidence.md) exposes proposed mappings and explicit gaps; semantic review remains required |
| Package/release safety | Both SDKs/tooling pass; archive, immutable tag and pub.dev identity verified | Independent routing retained; no stable publication authorized by a reference pass |

For #167, maintainers must review the shared receipts and complete the
[client conformance matrix](client-sdk-conformance-matrix.md) before closing the
remaining acceptance work. Preserve the beta migration history, name the supported
provider versions, record final canonical receipts against published SDK `0.0.1` and IntelliToggle
client provider `0.0.1-beta.4`. SDK publication and main promotion are complete;
remaining semantic/provider/platform acceptance stays open.
The server's release identity remains independent.

No checkbox for two providers or stable readiness should be completed from
this harness PR alone. Run the adapter in each canonical provider repository,
retain raw JSON/logs, and link provider-specific failures to focused issues.

## Current published-pair rerun

SDK 0.0.1 and IntelliToggle client provider 0.0.1-beta.4 are published and both
support Dart 3.10+. Historical table receipts above retain their original source
identities. Brian reported a local final-pair v2 VM/Chrome pass on October 7;
the canonical release owner must still attach a raw receipt from the planned v4 contract for the published
pair. Use `tool/client_provider_evidence.py --hosted-sdk-version 0.0.1` when the
consumer resolves pub.dev: the collector compares every official archive file
and rejects extra runtime files. The harness still resolves from its exact
reviewed checkout. Preserve the dependency graph/lockfile in each receipt.

Provider-owned transport-loss/recovery tests are linked from each canonical
receipt rather than imposed as a generic transport scenario. Lifecycle contracts
require the corresponding interfaces; stateless providers need separate review.
