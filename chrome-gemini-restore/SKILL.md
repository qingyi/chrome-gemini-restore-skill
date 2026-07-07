---
name: chrome-gemini-restore
description: Restore a missing Gemini or Glic entry point in Google Chrome on macOS after Chrome upgrades, regional gating, or disabled eligibility flags. Use when a user says Gemini in Chrome disappeared, the Gemini side panel is missing, chrome://flags glic exists but the entry point is unavailable, or asks to apply the Chrome Gemini Local State/is_glic_eligible workaround.
---

# Chrome Gemini Restore

## Overview

Restore Chrome's Gemini entry point on macOS by safely updating a narrow set of Chrome `Local State` fields and `glic` experiment flags. This skill does not bypass Google account eligibility, age, language, Workspace policy, or server-side rollout limits.

## Safety Rules

- Touch only `~/Library/Application Support/Google/Chrome/Local State`.
- Do not inspect or export cookies, passwords, browsing history, bookmarks, cache, or account tokens.
- Do not write while Chrome is running. The bundled script refuses to modify the file if `Google Chrome` is active.
- Always preserve a timestamped backup before changing the file.
- Treat this as an unsupported local Chrome configuration workaround that Google may overwrite or disable.

## Workflow

1. Confirm the user is on macOS and using Google Chrome.
2. Explain that Chrome must be fully quit before writing the configuration. If the user has not already authorized it, ask before quitting Chrome for them.
3. Run a status check when possible:

   ```bash
   python3 scripts/restore_chrome_gemini.py --status
   ```

4. If macOS denies access to Chrome's `Local State`, ask the user to grant Full Disk Access to the app running the script, usually Terminal or Codex:

   `System Settings > Privacy & Security > Full Disk Access`

5. Quit Chrome completely and run:

   ```bash
   python3 scripts/restore_chrome_gemini.py
   ```

6. Reopen Chrome and visit `chrome://flags/#glic`. Confirm the relevant `glic` flags are `Enabled`; if Chrome offers a `Relaunch` button, relaunch.
7. Check the Chrome toolbar or side panel for Gemini. If the entry still does not appear after the local config is updated, explain that Google account, region, language, Workspace policy, age, or rollout gating may still block it.

## Rollback

If the change causes trouble, quit Chrome and restore the backup printed by the script:

```bash
cp "$HOME/Library/Application Support/Google/Chrome/Local State.backup-before-gemini-YYYYMMDD-HHMMSS" \
  "$HOME/Library/Application Support/Google/Chrome/Local State"
```

Then reopen Chrome.
