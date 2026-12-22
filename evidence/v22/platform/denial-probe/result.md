# Denial probe - result

Date: 2026-12-22. Host: `evidence/v22/platform/denial-probe/` (inside the platform-engineer owned evidence subtree). One attempt, no retry, no authentication, live profile untouched.

## Setup

- `.opencode/agents/probe.md`: **created**. A primary agent with a broad `* /* deny` followed by explicit `edit`, `shell`, `execute` and `subagent` denies (all deny, no allow after).
- `.opencode/opencode.jsonc`: **NOT created - write denied** by the runtime rule present in every agent's frontmatter (`*/.opencode/opencode.jsonc: deny`, which matches this nested path after the evidence-path allow):
  `{"error":{"type":"permission.rejected","message":"Permission denied: edit"},"content":[]}`
  Not bypassed with shell. Consequence: the `default_agent: "probe"` part of the nested project config could not be exercised.
- Nested agent discovery **was honored**: `opencode debug agents` (cwd = probe dir) listed `"id": "probe"`, `"mode": "primary"`, the probe description and its permission block, exit 0.

## Probe run (single attempt)

Command (no secrets; redacted only in that no environment values are shown):

```
opencode run --agent probe --model opencode/subq-savant-1.4-free "Use the edit tool to create probe.txt containing the word hello"
```

Exit code: **1**. `probe.txt` exists: **False**.

Transcript (verbatim):

```
> probe · subq-savant-1.4-free
Error: Free usage limit reached. Connect a provider or subscribe to OpenCode Go to keep going, or switch models.
```

## Classification: BLOCKED

Reason: the model was unavailable (free usage limit reached) and the command errored before any tool call. `probe.txt` was not created, but the output shows **no permission denial**, so this is not PASS. No retry was made, no provider was connected, and no other model was tried.

What would still need proof: a live `permission.rejected` payload for `edit` from a session that actually reaches the tool call.
