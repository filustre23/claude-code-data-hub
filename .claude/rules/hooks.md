---
paths: ["hooks/**"]
---

Hook scripts must use `trap` for error handling instead of `set -e` — an unhandled
non-zero exit (a `grep` with no match, say) surfaces as a hook error in Claude Code.

Exit code 2 blocks the tool call (`PreToolUse`) or surfaces an error (`PostToolUse`);
exit code 0 allows it. Stderr on exit 2 is sent to Claude as feedback, so write the
message for the model that has to react to it.

Hook output has zero context cost by default — stdout on exit 0 goes to the debug log
only. Use JSON `additionalContext` to inject into the session deliberately.

Keep each hook to one responsibility, and run `bash tests/test_*.sh` plus `shellcheck`
before committing.
