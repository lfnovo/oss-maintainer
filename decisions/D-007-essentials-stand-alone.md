---
id: D-007
title: "What a repository needs does not depend on the plugin"
status: active
refines: [D-002]
---

# D-007: What a repository needs does not depend on the plugin

## Context

Most contributors, and their agents, do not have this plugin installed. A rule that exists only in a skill does not reach them.

## Decision

The rules a contribution is judged by, the decision records and the checks in CI are complete in the repository. The plugin helps to write, apply and update them. Uninstalling it removes the help, not the rules.

## Alternatives considered

- **Point to the skill from the repository.** It leaves out everyone who does not have it.

## Consequences

- A script that CI needs is copied into the repository, and the plugin keeps the copy current.
