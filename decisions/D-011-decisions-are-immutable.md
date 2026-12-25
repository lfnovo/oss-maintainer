---
id: D-011
title: "A decision record is superseded, not rewritten"
status: active
pairs_with: [D-007]
---

# D-011: A decision record is superseded, not rewritten

## Context

Code records what a project is. Without a record of what it should be, each review argues the same choices again. A record that can be edited freely loses its history; one that can never be touched makes a clarification as heavy as a reversal ([#43](https://github.com/lfnovo/oss-maintainer/issues/43)).

## Decision

Each settled choice is one file. When the choice changes, a new file supersedes it and the old one stays. When only the wording gets more precise, it is amended in place, openly declared in the change that does it. Links point to older records only, and features are linked to decisions in a single place.

## Alternatives considered

- **One architecture document with the principles.** Each rule would live in two places ([D#33](https://github.com/lfnovo/oss-maintainer/discussions/33)).
- **Supersede for every edit.** Two files describing one rule, where the history was enough.

## Consequences

- An open question is not a record; it waits in a discussion or an issue.
- A number, once merged, always means the same decision.
