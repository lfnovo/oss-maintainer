---
id: D-014
title: "The plugin covers the life of a change on GitHub"
status: active
---

# D-014: The plugin covers the life of a change on GitHub

## Context

The plugin began with releases and grew to triage, review and community. Design and implementation came later, because that is where decisions are made or broken, and each workflow judged by a different standard while they were apart ([#31](https://github.com/lfnovo/oss-maintainer/pull/31)).

## Decision

It covers a change from the idea to what users receive: decisions, intake, design, development, review, release, community and smoke tests. Project management, roadmaps, other issue trackers and the conventions of a single organization belong to other tools.

## Alternatives considered

- **Stop at review and release.** The choices that review argues about are made earlier.

## Consequences

- It integrates with the review bots, changelog tools and pipelines a project already has, and replaces none.
- It depends on no other plugin.
