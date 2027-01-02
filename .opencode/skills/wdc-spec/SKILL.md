---
name: wdc-spec
description: Create, update, review, or promote feature specifications in doc/specs/ for wdc using the numbered NNN-slug.md convention and requirements template.
---

# wdc Spec Workflow

Use this skill when adding a new feature spec, migrating or updating an existing spec, or moving a spec from `Draft` to `Implemented` in `doc/specs/`.

## Rules

1. **Naming and numbering**
   - Every spec file is named `doc/specs/NNN-slug.md` (3-digit zero-padded sequential ID, kebab-case slug).
   - Pick the next unused ID by inspecting `doc/specs/` (do not reuse or renumber existing IDs).
   - An ID never changes when a spec moves from `Draft` to `Implemented`.

2. **Required template**
   - Base every new spec on `doc/specs/_template.md`.
   - Required sections:
     - Title: `# NNN — Feature Name`
     - Metadata bullets: `Status` (`Draft` | `Implemented`), `Availability` (`CLI`, `Interactive`, `CLI, Interactive`, `Internal`, or `TBD`), `Related`
     - `## Executive Summary` — 2–3 sentences on what the feature is and why it exists
     - `## Application Context` — entry point (CLI, interactive `/command`, TUI dialog, or internal), files/storage touched, related specs/modules
     - `## Functional Requirements` — numbered list (`FR-1`, `FR-2`, ...)
     - `## Non-goals` — explicit out-of-scope items
     - `## Acceptance Criteria` — `- [ ] Given ..., when ..., then ...` checklist (check only once verified)
     - `## Edge Cases` — `null/empty`, `duplicates/idempotency`, `concurrency/race`, `permissions/visibility`, plus any known defects
     - `## Open Questions` — `Draft` only; remove once resolved and implemented

3. **Keep the index in sync**
   - Always update `doc/specs/README.md`:
     - Add new `Draft` specs to the **Draft** table with `ID | Spec | Feature | Availability | Source`.
     - When promoting a spec to `Implemented`, update its `Status`, remove resolved `Open Questions`, and move its row from **Draft** to **Implemented** (`ID | Spec | Feature | Availability`).

4. **Cross-references**
   - Link to other specs using their full numbered filename, e.g. `[settings](011-settings.md)`.

## Checklist before finishing

- [ ] File uses `NNN-slug.md` with the next unique 3-digit ID
- [ ] All template sections are present and concise
- [ ] `doc/specs/README.md` has the matching row and status
- [ ] Open questions are listed for undecided points instead of guessed
- [ ] Acceptance criteria checkboxes reflect verified behaviour only
