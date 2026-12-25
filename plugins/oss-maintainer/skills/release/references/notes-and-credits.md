# Notes, credits and announcement

Approved before anything is published. Use the project's own format when it has one (`[release].notes_source`, or the previous releases).

## Notes

One line on what the release is and how it was validated. Then, only the sections that apply: the main theme, new features, fixes, **breaking and behaviour changes** (numbered, each with its way out), thanks, a link to the changelog and the install line.

Write for the person who upgrades. Say what was not verified. A fix for a broken install or upgrade comes first and names who was affected.

## Credits

Nobody is left out.

1. Authors in the range, before the tag exists:
   `git log <last-tag>..<candidate-sha> --pretty='%an <%ae>' | sort | uniq -c | sort -rn`
2. Add the `Co-authored-by` trailers.
3. Map each name to a GitHub handle through their merged PRs. Read every page: a short list drops people without a warning.
4. One line per person, **@handle** and what they shipped, without e-mail addresses. Thank those who reported and tested. Leave bots out.

## Announcement

Name, version and why to upgrade; two or three lines on what is new; one line for operators when behaviour changed; the release link and the install line. The maintainer posts it.
