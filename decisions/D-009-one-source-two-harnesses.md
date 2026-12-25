---
id: D-009
title: "One source serves Claude Code and Codex"
status: active
---

# D-009: One source serves Claude Code and Codex

## Context

Maintainers use more than one agent, and copies drift apart.

## Decision

Skills are written once, in terms both harnesses understand. What differs, such as manifests or a subagent, is a thin adapter around the shared skill. A behaviour checked in one is not assumed in the other.

## Alternatives considered

- **One tree per harness.** Every fix would have to be made twice.

## Consequences

- A skill cannot rely on a tool, a variable or a feature that only one of them has.
