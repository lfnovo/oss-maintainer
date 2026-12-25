# When preparing could already publish

Find out what each workflow does before you merge or push anything in steps 1 to 4.

## A merge publishes

Keep the release PR and every fix unmerged until step 5, on a branch that cannot publish. The GO then names the PR head and base, the merge method, the commit the publishing job will check out and the tested digests.

That needs a pipeline whose input is known **before** the merge: it builds the pinned PR head, or it promotes the artifact that was tested. If it builds the merge commit, nobody can test in advance what will be published. Say that this setup is not supported, propose a workflow change, and stop. Never merge first to find out what comes out.

Check the head and the base again right before the merge, and use the platform's expected-head condition.

## A push publishes

Prepare and test the local commit without pushing it. The GO names the commit, the destination and the push. If the remote moved meanwhile, prepare a new candidate; never force the push.

## A release candidate for testers

First choice: the maintainer tests the local artifact, identified by its digest.

A remote tester needs something in a registry, and that is its own approval, separate from merges and from the GO. It names an immutable prerelease reference (`<version>-rc.<n>`), the digest, the registry and the push. Never use the final version or a rolling tag for it, and never overwrite an earlier candidate.

## Before the version exists

Notes and credits use `<last-tag>..<candidate-sha>`, not a tag that does not exist yet. For a first release, use the whole history. Installing from the index, pulling from the registry and checking the release page belong to step 6.
