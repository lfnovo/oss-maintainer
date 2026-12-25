# Adopting decision records

The project already made its decisions; they were never written down. Extract them as drafts for the maintainer to accept.

1. **Gather.** Architecture, vision, contribution and agent documents; issues and PRs closed with a reason; review threads that say "we always" or "we never"; the regularities of the code.
2. **Sort** each candidate with the table in `format.md`. Expect many to be conventions or plain descriptions of the code. Keep only what someone could break and a user would feel. The few that everything else narrows go first, and the rest `refines` them.
3. **Draft** the settled part of each one. Mark one you inferred only from the code. **When no source gives the reason, leave it out and ask**: an invented reason reads like a real one and nobody checks it later.
4. **Look for counterexamples in the code**, including where work is handed to an external engine or service. For each one the maintainer chooses: the code is wrong (an issue), the rule is too wide (narrow it), or it is an exception (say so).
5. **Draft `features.json`** from the user's side: the documentation and the public API, not the folder layout.
6. **Go through them one at a time** with the maintainer: the rule, what the code does today, your opinion, one question. Answers change, split and remove rules, so do not ask for a verdict on the whole set.
7. **Write what was accepted**, in one PR with `decisions/README.md` (template in `../../setup/templates/decisions/`), the script in `scripts/`, its checks in CI, and the Decisions section of the PR template. A document that stated a rule now links to it. Until that PR merges the numbers may still change; after it, never.
