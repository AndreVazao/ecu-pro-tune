# Rollback ownership and restore safety

## Data ownership

- `configs/` contains application-shipped profile templates. Rollback never writes to this directory.
- `runtime/profiles/` contains user-owned profiles. `backup_profile()` reads only from this directory and `restore_backup()` writes only to this directory.
- The tuning panel may snapshot a selected bundled template through `backup_config_profile()`; restoring that snapshot creates or replaces a user-owned profile with the same filename. It does not modify the bundled template.

## Integrity guarantees

- Backup bytes are snapshotted before publication.
- A unique temporary file is created in the backup directory, flushed and synchronized.
- Completed backups are published with hard-link create-if-absent semantics; collisions retry with a sequence suffix instead of overwriting.
- Restore validates strict JSON, rejects non-object payloads, and validates before creating a destination temporary file.
- Restore writes a unique temporary file in the user profile directory, flushes and synchronizes it, then atomically replaces only the user-owned destination.
- Temporary files are cleaned up after success and failure.

## Compatibility

Existing backup filenames remain readable. A legacy backup whose filename refers to a former `configs/` template now restores as a user-owned profile under `runtime/profiles/`. It never restores over the shipped template. Existing backup data is not moved or deleted.

## Scope

This change does not migrate paths to `%LOCALAPPDATA%\\ECUProTune`, delete old files, alter bundled templates, apply calibrations, communicate with an ECU, or perform hardware writes. Manual Windows acceptance remains required.
