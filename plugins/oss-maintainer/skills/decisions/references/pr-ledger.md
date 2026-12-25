# The decision ledger

Every change in behaviour says what it does to the project's decisions:

```markdown
## Decisions

- **Follows:** [D-004](decisions/D-004-hot-swap-first-defaults.md): defaults are the same across providers.
- **Contradicts:** none.
- **New:** the retry budget is per request, not per client.
```

- **Follows**: one line on *how*, so a reviewer can check it. `impact <feature>` finds the candidates.
- **Contradicts**: the PR waits until the decision changes, in a superseding file in this PR or an earlier one.
- **New**: a choice no decision covers. A person decides: revert it, accept it as a detail, or write the decision here.
- **Amends**, only when an active decision was edited in place: what it now says and why the choice is the same. The commit carries `Amends: D-NNN`.

A change that touches no choice says "none". A repository without decision records says so in one line. A PR that adopts them writes one **Adoption** line, with the number of decisions and the issues for the gaps it found.

## Risk label

It tells the maintainer where judgment is needed.

| Label | When |
|---|---|
| `low-risk` | Only follows |
| `needs-judgment` | Something new or amended, a decision superseded, or an adoption |
| `breaks-decision` | It contradicts a decision that has not changed. Do not merge |

## The three review questions

1. Does each "follows" hold? Read the decision, then the diff.
2. Does the diff contradict a decision it did not declare? Include the inherited ones.
3. Is there a choice no decision covers, even if the PR does not mention it?

An undeclared contradiction blocks. An undeclared new choice waits for the maintainer. A decision file in the PR is reviewed as text too: is it a decision, is it the invariant, does the code already contradict it? An amendment that is really a reversal blocks until it becomes a superseding decision.
