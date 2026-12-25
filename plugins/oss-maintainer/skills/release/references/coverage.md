# The coverage table

The unit is the **risk**, not the feature. For each change since the last release: what can it break, for whom, and what would show it? Start from `.maintainer/release/test-matrix.md`, which holds the risks this project checks every time.

| Check | Risk | How | What proves it worked | Needs | Who, and cost | When | Mandatory | Status |
|---|---|---|---|---|---|---|---|---|

- **Proof is an observed result, not an exit code.** A suite that tolerates a provider error does not prove a summary was generated. An extra that installs does not prove it runs. A server that starts does not prove a tool works.
- A change in shared code gets one check per consumer of that code.
- A suite left out of CI because it is slow or paid may still be the one that matters for this release.
- Every mandatory gate of the profile has a row. What `[release.gates].not_gates` lists informs and never blocks.
- A path with no credentials, device or budget is a `not-run` row, and the notes do not imply it was covered.
- Checks on the published artifact are marked "after publishing". They close the release; they are not a condition for the GO.
- Use commands and selectors that exist. Before you write a check for an error, confirm in the code that it is an error.

## Probes worth remembering

- Just under and just over every limit.
- Every value of an allowlisted parameter, not a sample, plus one invalid.
- Oversized, unknown and malformed input gives a clean error, not a crash.
- Streaming arrives in pieces.
- A new protection still lets the legitimate use through.
- A deprecated path still works.
- Upgrade with existing data, not only a fresh install.

## Manual checks

What needs real credentials, a device or a person's eye: the providers whose code changed, one full run of the expensive path, a look at every visible change. When a paid test fails, separate a real regression from an expectation that went stale and from an expired key.

A check the maintainer repeats by hand at every release is worth automating. Propose it when it costs less than doing it again.
