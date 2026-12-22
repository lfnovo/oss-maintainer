# The decision ledger and the risk label

Every change that touches behaviour carries a ledger: the decisions it follows, the ones it
contradicts, and the choices it makes that no decision covers. It is written by whoever opens
the PR (the `develop` and `open-pr` skills fill it), and checked by whoever reviews it
(`review-pr`).

## Ledger

```markdown
## Decisions

- **Follows:** [D-004](decisions/D-004-hot-swap-first-defaults.md): defaults are the same
  across providers, so swapping the provider needs no other change.
- **Contradicts:** none.
- **New:** the retry budget is per request, not per client. No decision covers it.
```

- **Follows** D-NNN: one line on *how* the change follows it. A bare list of ids is not a
  ledger; the reviewer has to be able to check the claim.
- **Contradicts** D-NNN: the PR is blocked until the decision changes first, in a file of its
  own (a superseding decision, in this PR or an earlier one). Saying it openly is the point:
  a contradiction found in review costs far more than one declared.
- **New**: a choice that no decision covers. A person decides what it becomes: revert it,
  accept it as an implementation detail, or write a decision in the same PR.
- **Amends** D-NNN (only when the PR edits an active decision in place): one line on what
  the wording now says and why the choice is the same (`format.md`, "Amend or supersede").
  The commit carries the matching `Amends: D-NNN` trailer, so `decisions.py check --base`
  accepts the edit.

Find the candidates with `decisions.py impact <feature-id>` for each feature the change
touches. Cite only ids that exist; `review-pr` checks them with the script.

When the repository has no decision records yet, skip the ledger and say so in one line.

An adoption PR (`adoption.md`) is the exception to the three lines: every decision in it is
new, so "Follows: none, New: all" tells the reviewer nothing. Write one line instead:

```markdown
## Decisions

- **Adoption:** 14 decisions written from existing behaviour. Where the code contradicts
  one, the gap is tracked in #41 and #42; the open questions are in Discussion #40.
```

It is labelled `needs-judgment`: the decisions themselves are the thing to judge.

## Risk label

The ledger decides the label, so the maintainer knows where to spend judgment:

| Label (canonical) | When | Meaning for the reviewer |
|---|---|---|
| `low-risk` | only **Follows**, nothing contradicted, nothing new | check the claims and the code; the direction is settled |
| `needs-judgment` | at least one **New** (a new feature always counts), or an **Amends** | a person must decide the new choice, or confirm the amendment is not a reversal, before merge |
| `breaks-decision` | a **Contradicts** without a superseding decision in the PR | do not merge until the decision changes first |

A PR that contradicts a decision *and* adds the superseding file is `needs-judgment`: the new
decision is the thing to judge.

The real label names come from `[labels].low_risk`, `[labels].needs_judgment` and
`[labels].breaks_decision` in the profile; without them, use the canonical names. Propose the
label with the ledger; apply it only with the maintainer's agreement, and never create a
label that does not exist without asking.

## The three review questions

A reviewer answers these before any line-level comment:

1. **Does each "follows" hold?** Read the decision, read the diff, say yes or show where not.
2. **Does it contradict anything it did not declare?** Check the decisions that govern the
   touched features, inherited ones included.
3. **Is there a choice no decision covers?** Name it, even when the PR does not.

A finding that recurs across PRs is a candidate decision: propose it as a draft, never as a
rule the reviewer invented.
