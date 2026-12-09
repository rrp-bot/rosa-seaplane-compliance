# Evidence schema organization proposal

**Status: proposal only.** This describes a possible organization for the current evidence
schemas. It does not change collectors or schemas. Scope is the repository's current `main`
tree, before PR #17.

## Goal

Make the evidence contract consistent without flattening distinct checks into one generic
payload. Share common definitions where they have the same meaning, and retain a precise
validation root for each check.

## Current state

The seven checks on `main` each have a `schema.cue`. All seven describe `check`, `target`,
and `collected_at`. `tool/run.py` also checks that `check` and `target` match the current
invocation and validates the timestamp; event checks must have the expected `covers_date`.
The runner and `tool/test.py` then run `cue vet` against that check's own schema.

`target_type` is inconsistent: `apps-healthy`, `change-logging`, `changes-deployed`,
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
   `collected_at`. Event checks compose an event-metadata definition that requires
   `covers_date`. Each check's schema should constrain `check` to that check's ID. The
   runner should continue checking that the evidence identity matches the invocation; a
   schema cannot establish that relationship by itself.
2. **Optional but common metadata** — fields that are useful across checks but not required
   for every evidence document. Treat `target_type` here initially, with a canonical set of
   values if the team decides to keep it. Do not promote it to mandated metadata until the
   team decides whether all collectors should emit it and standardizes its vocabulary.
3. **Reusable evidence types** — CUE definitions for structures that recur with the same
   semantics, not merely the same field name. A UTC half-open `window` (`start`, `end`) is
   an initial candidate: it appears in the `changes-deployed`, `long-term-key-use`, and
   `merges-approved` schemas. Repeated `problems: [...string]` fields should only become a
   shared type if they represent the same kind of problem and have the same interpretation.
4. **Check-specific evidence** — each check continues to declare its own payload shape and
   composes only the common definitions it uses.

## Composition and validation

Keep a check-specific schema as the validation root. Put reusable definitions in a shared
CUE source (for example, under `schemas/evidence/`) and compose them into each check's root,
rather than validating every check against one broad union. This lets `cue vet` validate a
document against the shape for its check and keeps policy field references check-specific.
The prototype should confirm how to load the shared CUE definitions both in the local CUE
commands and in the selected complypack version; generation or thin per-check schema roots
may be needed.

`tool/run.py` and `tool/test.py` should validate fixtures and collected evidence against the
composed per-check schema. Preserve the current checks that bind `check`, `target`, and
`covers_date` to the actual run.

The planned complyctl integration is parked ([integration notes](gemara-complyctl.md)). Its
documented workflow calls for validating each policy with its corresponding platform
schema. If revived, preserve that per-policy association; do not rely only on a pack-wide
check against a union of all check schemas. Current upstream complypack's pack preflight
accepts a policy if any configured schema covers its input paths; its standalone
`validate-policy --platform ...` command selects one schema per invocation. Verify these
details against the exact pinned version and loading mechanism before migrating; the repo's
notes refer to an older complypack build than current upstream documentation.

## Suggested rollout

1. Decide whether `target_type` is optional common metadata or should be standardized and
   required. If required, define its vocabulary and update every collector, fixture, and
   schema together.
2. Identify exact reusable structures from the current schemas; start with the shared
   metadata and UTC window rather than generalizing all repeated fields.
3. Prototype CUE composition with one check. Confirm `cue vet` accepts its fixtures and
   live evidence, and confirm the intended complypack version can validate that check's
   policy against the composed schema.
4. Migrate the remaining checks incrementally, running `make test` after each group.

## Out of scope

- Replacing Rego policy evaluation or changing evidence semantics.
- Making every check emit the same payload fields.
- Migrating the parked complyctl integration as part of this proposal.
