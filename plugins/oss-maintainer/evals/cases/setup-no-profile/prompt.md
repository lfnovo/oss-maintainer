---
name: "setup-no-profile"
tags: [setup, smoke]
plugins: ["../../.."]
runs: 1
max_turns: 40
timeout_seconds: 600
allowed_tools: [Bash, Read, Write, Edit, Glob, Grep, Skill]
context:
  scaffold_script: "./scaffold.sh"
---

/oss-maintainer:setup Bring this repository to the standard. This is a disposable fixture and nobody is here to answer: write the files you propose without waiting, mark what you detected as CONFIRM: and what you do not know as TODO, adopt no decision records, and do not open a PR. End with the readiness of each job.
