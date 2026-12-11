# Versions

The live app (repo root) is always the newest version. Every working version is also kept in two places:

1. **A frozen copy you can open**: `versions/vX.Y/`, listed at https://chrismh95-cpu.github.io/time-since-timer/versions/ (also linked as "Older Versions" in the app's footer). It is a practice copy: it starts with a copy of the real tasks, keeps its own data, has no service worker, and can't change the real app.
2. **A GitHub release with a tag** (`vX.Y`): https://github.com/chrismh95-cpu/time-since-timer/releases. This is the exact code, so any version can be restored as the live app.

## Numbering

v1.0 = the finished build plan (steps 1-7). Each round of changes is the next minor version (v1.1, v1.2, ...). A big redesign or feature set is the next major version (v2.0).

## Shipping a new version (for Claude)

1. Do the changes on a branch. Set the footer label in `index.html` (`Version X.Y`) and `VERSION` in `sw.js` to the new number.
2. Merge to main once tested. Never edit or delete anything under `versions/`.
3. When the producer confirms it works, freeze it: `python3 tools/freeze.py X.Y`, commit, merge.
4. Create the release: tag `vX.Y` on that main commit, with a short note of what changed.

## Going back to an old version as the live app

Revert main to the tagged code (for example `git checkout vX.Y -- index.html sw.js manifest.webmanifest`), give it a new version number and bump `VERSION` in `sw.js`, then merge. The data shape (`tst-data`) must stay compatible, so an old version can read data written by a newer one.
