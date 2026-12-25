---
id: D-008
title: "What is specific to a project stays out of the engine"
status: active
refines: [D-002]
---

# D-008: What is specific to a project stays out of the engine

## Context

The plugin was generalized from the workflows of a few repositories, with their ports, labels and names in the instructions.

## Decision

Skills hold only what is true for any repository. Names, commands, labels, languages and policies come from the project's profile and documents, which refer to the project's own commands instead of copying them.

## Alternatives considered

- **One version of the plugin per project.** An improvement in one would not reach the others.

## Consequences

- A value nobody confirmed is marked as such, and blocks only the job that needs it.
