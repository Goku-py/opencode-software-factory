---
description: "Denial probe: every tool is denied; used only to observe a live permission rejection."
mode: primary
permissions:
  - action: "*"
    resource: "*"
    effect: deny
  - action: "edit"
    resource: "*"
    effect: deny
  - action: "shell"
    resource: "*"
    effect: deny
  - action: "execute"
    resource: "*"
    effect: deny
  - action: "subagent"
    resource: "*"
    effect: deny
---
# Denial probe

This agent exists only to observe a live per-tool permission denial. It has no
allowed tools. If a tool call is attempted, the runtime must reject it.
