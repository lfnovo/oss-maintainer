---
id: D-001
title: "The maintainer decides; the agent prepares"
status: active
---

# D-001: The maintainer decides; the agent prepares

## Context

Agents made code and text cheap, and judgment is what stays scarce. The plugin acts in public under the name of a person who answers for the project, in places where a mistake is seen before it can be undone.

## Decision

The agent investigates, drafts, executes and checks inside what the maintainer authorized. Anything public, or hard to undo, waits for a yes to the exact thing that will happen. An authorization covers what it names and lasts while its conditions hold. With nobody to answer, the agent delivers drafts and changes nothing public.

## Alternatives considered

- **Ask before every step.** Approvals that did not carry a new decision were the main complaint in the first real release ([#25](https://github.com/lfnovo/oss-maintainer/issues/25)).
- **Trust the agent with public text.** The project's voice belongs to its maintainers.

## Consequences

- Skills group what needs a yes into as few questions as possible, each with a recommendation.
- A skill that changes public state runs only when someone calls it by name.
