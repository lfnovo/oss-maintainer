---
id: D-013
title: "Bundled scripts need only Python"
status: active
refines: [D-007]
---

# D-013: Bundled scripts need only Python

## Context

The scripts run in other people's repositories, in their CI and in disposable machines.

## Decision

A bundled script uses only the Python standard library and installs nothing.

## Alternatives considered

- **A separate command-line package.** One more thing to install and version before the first check ([#31](https://github.com/lfnovo/oss-maintainer/pull/31)).

## Consequences

- Some formats, such as YAML, are read with care and not in full, and the documentation says so.
