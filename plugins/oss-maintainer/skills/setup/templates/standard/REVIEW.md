# Reviewing a pull request

What blocks a merge, for people and bots alike. Judge by the active [decisions](decisions/INDEX.md), then [ARCHITECTURE.md](ARCHITECTURE.md), then [AGENTS.md](AGENTS.md), and name the rule in the finding. A preference with no rule behind it does not block.

## Severity
<!-- shared: kept current by the oss-maintainer `setup` skill; delete both markers to make this text yours -->

| Level | Use it for |
|---|---|
| **P1, blocks** | A bug you can demonstrate with an input and its wrong result; a broken public contract; an active decision contradicted; a leaked secret; an acceptance criterion missing without a reason |
| **P2, fix or answer** | A missing test for changed behaviour; a sibling path left out; docs that contradict the code |
| **P3, optional** | Wording, style, naming. One comment for all of them |

## Every finding

- **One comment per root cause**, listing every place it appears. If a second fix lands on the same spot, question the design instead of asking for a third patch.
- **Proof.** Give the input, the result and the expected result. A claim about an external API links to its official docs; without a link, ask a question.
- **After a fix, read the whole diff again.** "Addressed" is a claim: check it in the code.
- An old bug the PR reveals: ask for it here if it is small and of the same kind, otherwise open an issue.
- When a finding repeats across PRs, say which document or check would have prevented it.
<!-- /shared -->

## What gets missed here

- TODO: what past reviews found late or more than once, from the last merged PRs.

## Decisions that matter most

- TODO: the few decisions a reviewer cites, one line each.

## Changelog

A missing entry for a change users can notice is a P2. Ask for **Breaking** only when working code has to change; a fix that restores the documented behaviour is not breaking.
