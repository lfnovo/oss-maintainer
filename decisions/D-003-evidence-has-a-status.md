---
id: D-003
title: "Every claim has evidence, and what did not run is never reported as passed"
status: active
---

# D-003: Every claim has evidence, and what did not run is never reported as passed

## Context

A verdict is useful only if the reader can trust it without repeating the work. Missing credentials, a provider that failed or a browser that was not there are easy to write as success.

## Decision

Every check ends as passed, failed, not run or not applicable, with what was observed. What was verified is told apart from opinion. Accepting a risk is recorded beside the result and does not change it. Evidence holds for what it tested, and is repeated when that changes.

## Alternatives considered

- **A single "tests pass".** It hid paths that never ran.
- **Run everything again after any change.** It discards valid evidence; what matters is whether the thing tested changed ([#18](https://github.com/lfnovo/oss-maintainer/issues/18)).

## Consequences

- A release or a smoke test can end as NO-GO only because something could not be checked.
