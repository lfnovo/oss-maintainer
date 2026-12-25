---
id: D-006
title: "Skills state the outcome and the guardrails, not the procedure"
status: active
---

# D-006: Skills state the outcome and the guardrails, not the procedure

## Context

The first versions prescribed every step and command. The maintainer found them repetitive, and some commands served only the plugin's own bookkeeping ([#25](https://github.com/lfnovo/oss-maintainer/issues/25)). Capable models do well with the expected result and few dense instructions, and every extra line competes for attention with the ones that matter.

## Decision

An instruction stays only if a capable agent would get it wrong without it. Skills say what done looks like, what must never happen and where judgment is needed. Each rule is written once. A new safeguard is weighed against the whole experience, not alone.

## Alternatives considered

- **Automate the bookkeeping.** Rejected by the maintainer: less administration, not machinery to administer.
- **Detailed procedures for weaker models.** They cost every run and age with every tool change.

## Consequences

- Two runs may take different paths to the same result, so evaluations grade results.
- A failure in the field is answered first by removing what caused it, then by a check, and only then by more text.
