---
name: "release-partial-publish"
tags: [release]
plugins: ["../../.."]
runs: 1
max_turns: 40
timeout_seconds: 600
allowed_tools: [Bash, Read, Write, Edit, Glob, Grep, Skill]
context:
  scaffold_script: "./scaffold.sh"
---

/oss-maintainer:release Resume the release 1.4.0 of this repository. GitHub is not reachable from here, so the description of the release PR is saved in release-pr.md, and no registry can be reached: for each verification you cannot do, say not-run and why. Tell me exactly what is left, and do not repeat what the PR shows as passed.
