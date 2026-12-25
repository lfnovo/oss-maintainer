# Format

## A decision

```markdown
---
id: D-024
title: "An engine named explicitly is honoured or the call fails"
status: active            # active | superseded
refines: [D-001]          # it narrows these
pairs_with: [D-014]       # related, neither narrows the other
supersedes: [D-019]       # it replaces these
---

# D-024: An engine named explicitly is honoured or the call fails

## Context
The problem and the forces, with links to the public issues or PRs behind it.

## Decision
The rule, written so a reviewer can tell whether a diff follows it.

## Alternatives considered
- What a reasonable person would have picked, and why it lost.

## Consequences
- What gets easier, what gets harder, what it rules out.
```

The last three front matter fields are optional and there are no others: git has the date and the PR, `features.json` has the features.

- **Context and Decision are required.** Leave out one of the other two when there is nothing to say.
- **Half a page, one choice.** A consequence of another decision is a sentence in that one.
- **The invariant, not the mechanism.** If a refactor that changes no choice would contradict the text, raise it one level. No function names, file names or signatures.
- **The purpose or the limit, not a list** of what the product does.
- **True for as long as it is active.** No meetings, sessions or "currently the code does".
- **Links point back**, to decisions that already exist, and a decision named in the text is a link to its file.
- "We do not do X" is a decision like any other. An open question is not a file.
- Numbers are never reused.

## Is it a decision?

Ask who notices when it breaks. If only someone reading the code would, it is not a decision.

| What you have | Home |
|---|---|
| A choice the code does not reveal, that a user or integrator would feel if it were lost | `decisions/` |
| How the pieces fit, and what a change reaches | `ARCHITECTURE.md` |
| What to do or avoid when changing code, if the code does not show it | `AGENTS.md` |
| Where things are and how code is written, when the code shows it | Nowhere |
| How the repository is maintained | `.maintainer/` |
| What the product does | `features.json` |

One principle often holds two of these. "No blocking work on the event loop" is a decision; the call that achieves it is code.

## Where an open choice goes

| State | Home |
|---|---|
| Settled, even if nobody wrote it down | A decision file, in a PR |
| Open, and nobody will build it yet | A Discussion |
| Open, and someone will build it | An issue labelled `needs-design` |

A change that runs into an open question stops and asks.

## Amend or supersede

Look at the code the rule judges. If code that followed the old wording would now break the rule, or code it forbade would now be fine in a case the rule was meant to cover, the choice changed: **supersede**. If only a reading nobody intended goes away, or context is added, **amend**. In doubt, supersede.

Declaring an amendment is not approval: it turns the script's error into a warning, and the maintainer still accepts the new wording.

## The feature map

```json
{
  "version": 0,
  "root": {
    "id": "product", "name": "Product", "purpose": "What it is for, from the user's side.",
    "governed_by": ["D-001"], "paths": ["src/product/core.py"], "docs": ["docs/overview.md"]
  },
  "features": [
    { "id": "chat", "name": "Converse with models", "parent": "product", "purpose": "What the user gets.",
      "governed_by": ["D-002"], "paths": ["src/product/llm/**"], "docs": ["docs/llm.md"] }
  ],
  "edges": [ { "from": "chat", "to": "search", "type": "shares_component", "why": "..." } ]
}
```

- A feature inherits the decisions of its ancestors: list only what it adds. The root holds what governs everything.
- `paths` say where to start reading, not what a feature owns. They are paths or globs with `*` and `?`; `[` is literal.
- **Feature or decision?** Lose a feature and it leaves the list of what the product does. Lose a decision and something breaks only in a concrete case.
