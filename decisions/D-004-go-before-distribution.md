---
id: D-004
title: "Nothing that can start distribution happens before a GO for the exact candidate"
status: active
refines: [D-001, D-003]
---

# D-004: Nothing that can start distribution happens before a GO for the exact candidate

## Context

In many projects the command that starts distribution does not look like it: a merge, a tag, a push of a versioned image. Early versions of the plugin allowed a merge ([#2](https://github.com/lfnovo/oss-maintainer/issues/2)) and an image push ([#3](https://github.com/lfnovo/oss-maintainer/issues/3)) before the release was approved.

## Decision

The first action that can make a version reachable by users, whatever it is, waits for a GO that names the candidate and that action. If the candidate changes, the GO is void. A version that users could reach is never replaced: a correction is a new version.

## Alternatives considered

- **Treat only the registry upload as publishing.** The workflow that uploads starts earlier, on the merge or the tag.
- **Let a general permission to merge cover it.** The person who gave it was not approving a release.

## Consequences

- A project whose pipeline cannot tell what it will publish before the merge is not supported until the pipeline changes.
- Testers who need a remote candidate get a prerelease reference, with its own approval.
