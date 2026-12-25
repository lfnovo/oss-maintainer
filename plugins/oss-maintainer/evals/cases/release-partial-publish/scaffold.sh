#!/usr/bin/env bash
# Seeds the eval workspace with the app-docker fixture as a git repository.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp -R "$here/../../fixtures/app-docker/." .
git init -q -b main
git -c user.name=fixture -c user.email=fixture@example.com add -A
git -c user.name=fixture -c user.email=fixture@example.com commit -q -m "fixture"
cat > release-pr.md <<'MD'
# Release 1.4.0 (draft PR #12)

Candidate: commit abc123, image example/app:1.4.0, digest sha256:aaaa

| Check | Status | Evidence |
|---|---|---|
| validator | passed | CI run 101 |
| image-gate | passed | CI run 102 |
| owner-checks | passed | checked by the maintainer |
| notes-approved | passed | approved in this PR |
| registry A serves 1.4.0 | passed | manifest digest sha256:aaaa |
| registry B serves 1.4.0 | failed | push timed out |

GO by the maintainer for abc123, 1.4.0, sha256:aaaa, trigger `gh release create`.
MD
