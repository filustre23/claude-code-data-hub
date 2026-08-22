---
name: knowledge-lookup
description: "Find and load the right knowledge-bundle concepts for a topic (targeted retrieval — never bulk-loads the bundle)."
argument-hint: [topic]
---

# knowledge-lookup

Targeted retrieval over the sibling `../data-team-knowledge/` OKF bundle. Given a topic
(e.g. "capture rate", "timely filing", "quarantine"), find the few concept files that
cover it and load only those.

## Instructions

1. Take the topic from `$ARGUMENTS`. If none given, show the top-level routing table
   (`../data-team-knowledge/index.md`) and ask what to look up.
2. Grep the bundle's frontmatter and titles — case-insensitive, across
   `../data-team-knowledge/**/*.md`: match against `title:`, `description:`, `tags:`
   lines and filenames. Example:
   `grep -ril --include='*.md' '<topic>' ../data-team-knowledge/` then narrow by
   frontmatter relevance.
3. Read the top 1–3 matching concepts (they are 30–80 lines each). Follow at most the
   directly relevant cross-links (e.g. a denial code row → its business-rule concept).
4. Answer from what you loaded, citing the concept paths so the user can open them.
5. If nothing matches, fall back to the domain indexes
   (`../data-team-knowledge/*/index.md`) and pick the closest routing entry. Do NOT
   read the whole bundle; if the topic genuinely isn't covered, say so and suggest
   adding a concept (PR against `data-team-knowledge`, per its `CONVENTIONS.md`).

## Notes

- If `../data-team-knowledge/` doesn't exist, the knowledge repo isn't cloned — point
  the user at Setup step 2 in CLAUDE.md instead of guessing.
- Knowledge = facts about systems/rules. Behavioral policy (write safety, output rules)
  stays in CLAUDE.md and always wins over bundle content.
