# Archetype `app-docker`

Users pull and run an image. A green suite on the default branch does not prove that the image works.

**Gate** (steps 2 and 3): `[artifacts.docker].gate`, on an image built from a clean worktree of the candidate commit. An untracked file that `.dockerignore` misses would otherwise get in.

- **Fresh install:** on an empty data directory it starts, migrates, answers its health check and completes the smoke journey.
- **Upgrade:** the previous version, pulled from the registry, runs with data; the new image replaces it; the data survives and the journey completes.
- **What unit tests cannot see:** process supervision, environment variables that reach the workers inside, proxy settings, optional runtimes that stay off by default.

**Identity:** the manifest digest per registry and variant. The pipeline may build another image, so step 6 looks at the published one.

**Publishing.** Pushing `image:<version>` to a public registry distributes that version, even if `latest` does not move. That push and the move of a rolling tag both need the GO. A published version is never rebuilt or moved: a correction is a new version, a new cut and a new GO.

**Manual checks** use the local candidate, by digest, with a copy of real data when realism matters. For a remote tester, see the release candidate section in `../publishing.md`.

**Verify** (step 6) every combination of `registries` × `variants`, and the rolling tag after it moves. Each must list every platform in the profile:

```bash
docker manifest inspect <registry>/<image>:<version><variant> | jq -r '[.manifests[].platform.architecture] | unique'
```

A fresh pull starts and answers its health check.
