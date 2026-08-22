---
name: workflow-release-notes
description: "Generate release notes from recent git changes."
argument-hint: [since-ref]
allowed-tools: Bash(git log *) Bash(git diff *) Bash(git tag *)
---

# /workflow-release-notes

Generate a release document summarizing all changes in the repo since the last release (or a given date/range).

## Usage

```
/workflow-release-notes                          # Changes since last release in docs/release-notes/
/workflow-release-notes since 2026-03-20         # Changes since a specific date
/workflow-release-notes v1.0..v2.0               # Changes between two tags/refs
```

## Steps

### 1. Determine the range

- If a date or ref range is provided as `$ARGUMENTS`, use it
- Otherwise, find the most recent file in `docs/release-notes/` and use its date as the starting point
- If `docs/release-notes/` is empty, use all commits on the current branch

### 2. Gather changes

Run these git commands to collect the raw data:

```bash
# Commits in range
git log --since="<start_date>" --format="%h %s%n%b---"

# File change stats
git diff <start_ref>..HEAD --stat

# Detailed diff (for understanding what changed)
git diff <start_ref>..HEAD --name-status
```

### 3. Analyze and categorize

Group changes into these categories (skip empty categories):

| Category | Description |
|----------|-------------|
| **What's New** | New skills, hooks, integrations, major features |
| **What Changed** | Updated files, refactored code, config changes |
| **What's Removed** | Deleted files, deprecated features, removed code |
| **Setup / Migration** | Steps existing users need to take after pulling |

For each item, include:
- What changed and why (not just file names)
- Links to relevant files (relative paths)
- Impact on users (do they need to do anything?)

### 4. Generate the release document

Write the release notes to `docs/release-notes/<date>.md` using this template:

```markdown
# Release Notes — <YYYY-MM-DD>

**Release:** Claude Code Data Hub <version or descriptor>
**Date:** <full date>
**Author:** <git user.name>

---

## Summary

<2-3 sentence overview of the release — what's the headline?>

---

## What's New

### 1. <Feature Name>
<Description, key files, user impact>

## What Changed

### Updated
- **<file or component>** — <what changed>

### Removed
- **<file or component>** — <why removed>

---

## Setup for Existing Users

<Steps users need to take after git pull, if any>

---

## Stats

| Metric | Value |
|--------|-------|
| Files changed | <n> |
| Lines added | <n> |
| Lines removed | <n> |
| Net change | <+/- n> lines |
```

### 5. Present to user

After writing the file, display:
- The file path
- The summary section
- Ask if they want to adjust anything before finalizing

## Notes

- Keep descriptions user-facing — explain impact, not just file diffs
- Group related file changes under a single feature heading rather than listing files individually
- Use the existing `docs/release-notes/` files and `docs/release-notes/` as style reference
- If there are uncommitted changes (working tree is dirty), mention them separately at the end
