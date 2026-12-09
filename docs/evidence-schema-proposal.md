# Evidence schema organization proposal

**Status: prototype implemented on this branch.** Scope is the repository's current `main`
tree, before PR #17. This refactor changes schema organization and validation, not the
evidence emitted by collectors or evaluated by Rego.

## Goal

Make the evidence contract consistent without flattening distinct checks into one generic
payload. Share common definitions where they have the same meaning, and retain a precise
validation root for each check.

## Current state

The seven checks on `main` each have a `schema.cue`. All seven describe `check`, `target`,
and `collected_at`. `tool/run.py` also checks that `check` and `target` match the current
invocation and validates the timestamp; event checks must have the expected `covers_date`.
Before this refactor, each check schema repeated these fields where applicable.

The refactor uses CUE's required-field marker (`!`) for mandated and check-specific fields.
An ordinary CUE field declaration constrains a value when present, but does not itself
require that field to appear in the evidence. Existing `?` declarations remain optional.

Before this refactor, `target_type` was inconsistent: `apps-healthy`, `change-logging`, `changes-deployed`,
`long-term-key-use`, and `no-long-term-keys` require it; `merge-gate-enforced` and
`merges-approved` do not. Its existing values include `aws_accounts`, `aws-account`,
`deployment-cluster`, and `deployment-pipeline`. The collector instructions do not list it
as required, and no runner or reporting code currently consumes it. The environment/check
configuration already determines the target category.

The payloads are genuinely different. For example, `apps-healthy` has applications,
`change-logging` has Prowler findings, and `merges-approved` has pull requests. A single
open-ended payload schema would not validate those check-specific shapes.

## Proposed layers

1. **Mandated metadata** — the common evidence envelope: `check`, `target`, and
   `collected_at`. The common schema also requires `covers_date` and a UTC half-open
   `window` for event checks. Each check's schema constrains `check` to that check's ID.
   The runner continues checking that the evidence identity matches the invocation; a
   schema cannot establish that relationship by itself.
2. **Optional but common metadata** — fields that are useful across checks but not required
    for every evidence document. Treat `target_type` as an optional string here initially.
    Do not promote it to mandated metadata until the team decides whether all collectors
    should emit it; canonicalize its current values (`aws_accounts` vs. `aws-account`)
    before adding an enum.
3. **Reusable evidence types** — CUE definitions for structures that recur with the same
   semantics, not merely the same field name. A UTC half-open `window` (`start`, `end`) is
   an initial candidate: it appears in the `changes-deployed`, `long-term-key-use`, and
   `merges-approved` schemas. Repeated `problems: [...string]` fields should only become a
   shared type if they represent the same kind of problem and have the same interpretation.
4. **Check-specific evidence** — each check continues to declare its own payload shape and
   composes only the common definitions it uses.

## Composition and validation

Keep a check-specific schema as the validation root. `schemas/evidence/common.cue` defines
the shared metadata and reusable structures; `tool/evidence_schema.py` composes that source
with the selected check's schema into one temporary CUE file. This lets `cue vet` validate a
document against both contracts without turning every check into one broad union.

`tool/run.py` and `tool/test.py` validate fixtures and collected evidence against the
composed per-check schema. The runner retains its checks that bind `check`, `target`, and
`covers_date` to the actual run.

The planned complyctl integration is parked ([integration notes](gemara-complyctl.md)). Its
documented workflow calls for validating each policy with its corresponding platform
schema. If revived, materialize the same common-plus-check composition for each policy;
do not rely only on a pack-wide check against a union of all check schemas. Current upstream
complypack's pack preflight accepts a policy if any configured schema covers its input paths;
its standalone `validate-policy --platform ...` command selects one schema per invocation.
Verify these details against the exact pinned version before migrating; the repo's notes
refer to an older complypack build than current upstream documentation.

## Remaining rollout and decisions

1. Decide whether to keep `target_type` as an optional string or standardize its values. If
   the team later makes it required, update every collector, fixture, and schema together.
2. Review whether other repeated structures have the same semantics before adding them to
   `common.cue`; `#CollectionMetadata` and `#UtcWindow` are the initial shared types.
3. Validate the composition with the pinned complypack version before reviving that
   integration.

## Out of scope

- Replacing Rego policy evaluation or changing evidence semantics.
- Making every check emit the same payload fields.
- Migrating the parked complyctl integration as part of this proposal.
