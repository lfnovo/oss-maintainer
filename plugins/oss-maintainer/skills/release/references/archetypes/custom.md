# Archetype `custom`

The project ships something else (this covers `npm-package` too, for now), and `.maintainer/release/runbook.md` has the commands to build, check, publish and verify it.

The steps and the ordering rule do not change. The runbook's gate must give an identity for what it tested (a digest, a checksum), and its verification must look at what users receive. When one of these is missing, `release` is incomplete here: propose the section instead of improvising commands.
