---
name: instruction-evaluation
description: Improve agent instructions using evidence from repeated failures.
---

# Instruction Evaluation

1. Record the observed failure and task evidence. Identify whether a deterministic check can prevent it.
2. Propose the smallest skill or instruction change and define a representative evaluation.
3. Compare outcomes, cost, latency and interventions where available. Check for regressions.
4. Have the orchestrator review the proposal before adoption. Do not silently expand permissions.
