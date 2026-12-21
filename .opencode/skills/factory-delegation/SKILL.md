---
name: factory-delegation
description: Factory Director delegation protocol — classify, contract-first, launch the ready frontier concurrently, verify outcomes, handle specialist failure, and record concurrency evidence. Load when coordinating specialist subagents.
metadata:
  opencode/autoinvoke: false
---

# Factory delegation

Identify independent tasks and assign one owner to each write scope. Start
ready subagents through the native `subagent` tool with agent ID, description,
scope, acceptance checks and dependencies. Each launch returns a sessionID
immediately. Launch the next ready child without waiting for completion.

Write a shared contract when dependent tasks need one. Read child completion
messages, inspect artifacts and run integration checks. Retry or reassign
failed work. Report actual session IDs and checks. Only claim concurrent
execution when timestamps or runtime evidence establish overlap.
