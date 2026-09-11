---
name: backup
description: Preserve irreplaceable non-Git material before a destructive transformation.
---

# Backup

This skill owns HOW to preserve irreplaceable untracked/raw/binary material. Whether backup is needed is owned by `CENTRAL/WORKSPACE_POLICY.md`.

1. Confirm the target cannot be reconstructed from Git history or source provenance.
2. Copy only the irreplaceable material to non-active archival storage.
3. Record source path, destination, reason, and hash/provenance.
4. Verify the copy before destructive work.

Do not duplicate ordinary tracked text/config/code; use Git history for rollback. Do not create a second current-state or authority document.