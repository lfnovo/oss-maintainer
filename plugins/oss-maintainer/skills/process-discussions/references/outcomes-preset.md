# Outcomes

| Outcome | When | The reply includes |
|---|---|---|
| **exploring** | A real problem that fits, with an open solution | Questions that shape the design |
| **incubating** | The direction is settled, the timing is not | What is settled, what it waits for, and that this thread stays its home |
| **graduated** | Someone will build it now and the spec is closed | The issue, already open |
| **parked until champion** | Valid, but it needs an owner from the community | What would bring it back, and how to volunteer |
| **combined** | Part of a theme that has a home | The link to that home |
| **answered** | It exists, is documented, or is declined | The answer, and where the docs fell short |
| **bug** | A defect someone can reproduce | The bug issue |

**Graduation** (`[discussions].graduation`). With `pull`, the default, an issue is born when someone will build it, not when the idea becomes clear: `ready` is a promise, and a list of good ideas with no builder is a stale backlog. Verified bugs and small items the maintainer will do next graduate at once. With `push`, an accepted proposal becomes an issue without a builder, and the reply says so.

**Closing** (`[discussions].close_on`):

- `answer`: close after the final answer. Anyone can reopen with a new argument.
- `graduated-work-landed`: close when the last fix reaches the default branch. Name the PRs, say it ships in the next release, and point testers to `[artifacts.docker].dev_tag` when there is one.
- `never`: report the status and leave the thread open.

**Home of a theme.** With three or more threads on one theme, broaden an existing one and link the others. With two, a link between them is enough.
