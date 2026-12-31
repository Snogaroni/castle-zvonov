---
description: Wrap up a Castle Zvonov session, update shared tracking docs, commit in the user's name (no co-author lines), push to origin/master, and release if ready.
---

# Wrap up this session

What the user wants to pass on (if provided): `$ARGUMENTS`

1. **Reach a clean stopping point.** Wait for any running build or copy to finish. Finish what is half done, or write down clearly where it stops.

2. **Verify actual state (don't rely on memory).** Prepend `C:\Program Files\Git\cmd;C:\Program Files\GitHub CLI;` to `$env:Path` if missing, then run:
   - `git status`
   - `git log origin/master..HEAD --oneline`
   - `powershell -ExecutionPolicy Bypass -File sync.ps1 builds`
   Scan the conversation for any user notes or ideas not yet written down.

3. **Update tracking files.**
   - `docs/STATUS.md`: current version, what works, what hasn't been tried, what's next. Keep it under 60 lines.
   - `docs/PLAN.md`: tick completed items and add any user notes not yet recorded.
   - `docs/LOG.md`: add a concise entry at the top (what was asked, what changed, version, what's left).
   - `docs/LESSONS.md`: add anything that broke or surprised us; remove anything proved wrong.
   - `docs/IDEAS.md`: add any new ideas for later (don't build them until asked).
   - `CHANGELOG.md`: verify every player-visible change is listed in plain words under its version (stamp date/time if ready, or `*Being made*` if still in progress).

4. **Back up builds.** If a BO3 build exists that isn't saved in `D:\Castle Zvonov builds`, run `powershell -ExecutionPolicy Bypass -File sync.ps1 save-build`. Never delete a saved build unless the user asks.

5. **Commit, push, and release.**
   - Make one commit per finished thing, in the user's name only (`Snogaroni`, **do NOT add `Co-Authored-By:` or AI attribution lines**).
   - Pull/rebase if needed and push to `origin/master`.
   - If a new version is ready for the user to try (browser castle or BO3 build) and has no GitHub release yet, run `powershell -ExecutionPolicy Bypass -File sync.ps1 release`. Never attach a built map or game files.

6. **Report concisely.** Tell the user in a few lines what got done and exact steps for what to try next.
