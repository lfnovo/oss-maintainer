# Audit — does the code still follow the decisions?

Decisions drift from the code in both directions: the code moves on without a superseding
decision, or a decision is written and the old code is never brought in line. An audit finds
both. It is judgment, so it is done by reading, not by matching file names.

## Scope

Run on the maintainer's request, on the default branch, after the records are merged. Pick
the scope with the maintainer: every active decision, the decisions that govern one feature
(`decisions.py impact <feature-id>`), or one decision and what refines it.

## Method

1. Run `decisions.py check` first; an audit on a broken graph reports noise.
2. For each decision in scope, one independent pass (a subagent where the runtime offers
   them, so one decision's reading does not colour the next). Give it the decision file, the
   decisions it refines, the features it governs with their `paths` and `docs`, and this brief:
   - read the rule, then the code where those features start, following imports as far as
     needed; `paths` are where to start, not a boundary;
   - report **holds**, **drifted** (with file and line, and what the code does instead), or
     **cannot tell** (what would settle it);
   - distinguish what was verified in the code from what is inferred;
   - change nothing.
3. Collect the passes into one report, grouped by decision, drifts first.

## Report

```markdown
## Audit: <scope>, <commit>

| Decision | Verdict | Where | Note |
|---|---|---|---|
| D-011 | drifted | providers/x.py:88 | fills `usage` with zeros instead of None |
| D-004 | holds | | |
| D-020 | cannot tell | | needs the list of declined provider requests |
```

For each drift, propose the route, and let the maintainer choose: fix the code (an issue, or
`ready` when it is small), or supersede the decision (a new file, through a PR). An audit
never edits code, decisions or the feature map, and posts nothing.
