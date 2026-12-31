# Dart Client SDK Releases

The Dart client SDK is independently versioned from the server SDK. Client
changes use the `openfeature_dart_client_sdk-v<version>` tag format and must not
require a server package release. Release Please opens separate component pull
requests so maintainers can merge the client release without publishing the
server package. Both SDKs live under `packages/`, so Release Please can scope
each proposal to the package directory that owns the change.

## Current releases

[Client 0.0.1](https://pub.dev/packages/openfeature_dart_client_sdk/versions/0.0.1)
and [server 0.1.0](https://pub.dev/packages/openfeature_dart_server_sdk/versions/0.1.0)
are published. Both are pre-1.0. Keep package publication separate from the
remaining conformance and platform reviews. See the
[version guide](sdk-version-support.md) and the
[historical beta.2 checklist](client-beta2-release-checklist.md).

## Preparing a release

The client configuration disables prerelease generation while retaining the
suffix-safe `simple` strategy, component-prefixed tag, version file and generic
pubspec/README updates. Neither component currently pins `release-as`.

The main squash message must contain a client-visible conventional commit type
or a `BEGIN_COMMIT_OVERRIDE` / `END_COMMIT_OVERRIDE` block with one conventional
commit per paragraph. Client `chore` entries are hidden. Release Please opens
separate draft component PRs only when the scoped notes qualify; these are not
publication approvals.

Before either component release:

1. Integrate the reviewed development candidate
   with fresh exact-head CI. Preserve the newest main release metadata.
   Preserve any branch shared by preparation and promotion PRs through the
   preparation merge; do not use GitHub's Delete branch action. After integration,
   verify the promotion tree equals the actual accepted development tree.
   Preview the actual promotion title/body and changed paths with the complete
   Release Please configuration, including changelog sections. Include a negative
   `chore`-only case; a synthetic `fix` commit alone does not prove this promotion
   will open both release PRs. The offline preview procedure is below.
2. Obtain applicable maintainer semantic/migration and provider/platform
   acceptance. Client gates in #117/#166/#167 and server conformance decisions
   in #121/#165 remain separate from passing builds and version changes.
3. Review the generated component PR's exact target and changelog. If a temporary
   `release-as` override is present, remove only that component's override in the same
   release PR before marking it ready. Keep this removal as the final change immediately
   before merge. Release Please normally rebuilds an open release PR when its
   release body changes; reapply and revalidate the removal after a rebuild.
   The required `test (ubuntu-latest, stable)` check runs the repository guard
   on ready PRs and in the merge queue. It rejects retained overrides at or
   beyond their milestone, while allowing intervening pre-milestone hotfixes.
   Retain the other component's pending target until its own review is complete.
4. Validate the staged package/dry-run, documented minimum/current Dart and
   Flutter/platform scope, exact hosted provider/consumer versions, migration
   and support documentation. Record remaining dispositions honestly.
5. Finalize current README/status/version instructions with the release, retaining
   historical beta changelogs and accurate conformance scope. Make the reviewed
   component PR ready only when its required acceptance is satisfied.
6. After normal merge, verify the distinct tag, publish workflow, pub.dev archive
   and consumer receipt. The first non-beta client tag was
   `openfeature_dart_client_sdk-v0.0.1`. The corresponding server tag was
   `v0.1.0`. Use the version of the component being released.

Resolve each SDK with its provider in a clean consumer without dependency
overrides. Keep the [client provider checks](client-provider-validation.md)
and [server provider evidence](server-conformance-evidence.md) separate.

### Offline promotion preview

Use Release Please 17.6.0 installed in an existing tooling directory; the preview
does not install packages, access credentials or publish. Export the actual
promotion PR JSON with `gh api repos/open-feature/dart-sdk/pulls/<number>` to a
UTF-8 file, then run from the clean candidate checkout:

```text
node tool/preview_release_promotion.cjs --release-please-dir <installed-package-directory> --pr-json <actual-pr.json> --output <receipt.json>
```

The tool reads all release configuration through Release Please's manifest
parser, derives the actual changed paths against the PR's base SHA, and previews
its title/body as the squash message. It requires both configured milestones to
produce draft PRs, verifies their version/README updates, and proves a hidden
`chore`-only client promotion is skipped. Re-export and rerun after any candidate,
PR title/body or release metadata change. This validates release generation;
maintainer acceptance and hosted release/publication evidence remain separate.

The sections below preserve the historical bootstrap and prerelease process.
They do not instruct the next non-beta release to reuse the beta override.

## Historical bootstrap release set

The repository-layout migration after server `v0.0.23` deliberately requires
one server repackaging release, `0.0.24`, alongside the first client beta release
proposal. This is a one-time migration decision rather than a coupling between
the two package versions. Release Please must still open separate server and
client release pull requests, and maintainers may review and merge them
independently.

Before merging the generated server `0.0.24` release pull request, curate its
changelog to describe the server package move and the required Git dependency
`path: packages/openfeature_dart_server_sdk`. Remove client-scoped changes and
repository-only DCO or branch-sync entries from the server changelog. The full
migration instructions remain in `doc/repository-layout-migration.md`.

Release Please owns both package changelogs. Before the first client release,
the client changelog contains only a non-rendered bootstrap marker mentioning
`0.0.1-beta.1`, which keeps the package dry-run warning-free while allowing the
generated entry to be the first visible heading. Do not prewrite that version
heading. The server changelog must not carry an `Unreleased` block above its
generated version entries.

## Historical first pub.dev publication

Automated pub.dev publishing can be configured only after a package exists.
For `0.0.1-beta.1`, an authorized OpenFeature publisher must:

1. Merge the reviewed client beta promotion to `main`.
2. In the generated client release PR, remove the one-time `release-as` setting
   from `release-please-config.json`. The repository test suite deliberately
   rejects a non-bootstrap manifest that retains this override. Verify that the
   PR still proposes `0.0.1-beta.1`, then merge it. Release Please updates the
   manifest from `0.0.0` and creates the
   `openfeature_dart_client_sdk-v0.0.1-beta.1` tag.
3. Check out that exact tag and run:

   ```text
   dart tool/stage_client_package.dart --dry-run
   dart tool/stage_client_package.dart --publish
   ```

4. Transfer the package to the verified `openfeature.dev` publisher on pub.dev.
5. Configure pub.dev automated publishing for this GitHub repository and the
   `openfeature_dart_client_sdk-v{{version}}` tag pattern.
6. Set the GitHub repository variable `CLIENT_PUBDEV_BOOTSTRAPPED` to `true`.

Until the repository variable is enabled, client release tags deliberately
print bootstrap instructions instead of silently attempting publication.

## Historical prerelease process

Release Please tracks the client from `packages/openfeature_dart_client_sdk`
and creates component-prefixed beta tags. The tag-triggered publish workflow
stages the package before publishing so the validated archive is identical to
the archive used for the manual first-publication bootstrap.

The package-local `.release-please-version` file and the generic marker on the
pubspec version keep prerelease suffixes intact; Release Please's Dart updater
treats a hyphenated prerelease suffix as Dart build metadata.

Before every client release, verify formatting, analysis, tests, Dart web
compilation, the staged pub.dev dry-run, and at least one external provider
against the exact release commit.
