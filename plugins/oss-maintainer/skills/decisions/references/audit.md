# Auditing the code against the decisions

Decisions and code drift apart in both directions. Finding where is judgment, so it is done by reading.

1. Agree on the scope with the maintainer: every active decision, one feature, or one decision and what refines it. Run `decisions.py check` first.
2. For each decision, read the rule, then the code where its features start, and follow it as far as needed. Judge each one apart from the others.
3. Report: **holds**, **drifted** (file, line and what the code does instead) or **cannot tell** (what would settle it), drifts first.

For each drift, propose one route: fix the code, or supersede the decision. An audit changes nothing.
