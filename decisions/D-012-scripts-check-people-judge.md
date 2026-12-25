---
id: D-012
title: "Scripts check what has one right answer; people judge the rest"
status: active
refines: [D-003]
---

# D-012: Scripts check what has one right answer; people judge the rest

## Context

Links, formats and statuses can be wrong without anyone noticing, and a script finds that every time. Whether code follows a decision depends on reading both.

## Decision

A bundled script reports only what can be proved from the files, and never infers whether a change respects a decision from the names it touches. It fails loudly when it cannot read what it needs, because silence reads as success.

## Alternatives considered

- **Infer violations from changed paths.** It produces confident noise about a question of meaning.

## Consequences

- A check that matters runs in CI; a judgment that matters goes to a person with its evidence.
