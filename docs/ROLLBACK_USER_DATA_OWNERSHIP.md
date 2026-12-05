# Rollback ownership and restore safety

## Data ownership

- \`configs/\` contains application-shipped profile templates. Rollback never writes to this directory.
- \`runtime/profiles/\` contains user-owned profiles. \`backup_profile()\` reads only from this directory and \`restore_backup()\` writes only to this directory.
- The tuning panel may snapshot a selected bundled template through \`backup_config_profile()\`; restoring that snapshot creates a user-owned profile with the same filename. It does not modify the bundled template.
- The tuning panel labels templates and user-owned profiles separately. A restored profile is listed as a user profile and is loaded from \`runtime/profiles/\`, not from \`configs/\`.

## Backup publication and integrity

- Backup bytes are snapshotted before publication.
- A unique temporary file is created in the backup directory, flushed and synchronized.
- Completed backups are published with hard-link create-if-absent semantics; collisions retry with a sequence suffix instead of overwriting.
- Symlinked profile sources and backup sources are rejected.
- Strict JSON parsing rejects malformed JSON, non-standard constants and numeric overflow; non-object payloads are rejected.

## Restore safety

- \`get_restore_target()\` validates the backup name and previews the destination without writing.
- \`restore_backup()\` refuses to replace an existing user profile unless the caller passes \`overwrite=True\`.
- New profiles are published with hard-link create-if-absent semantics, preventing a concurrent writer from being overwritten between the existence check and publication.
- Replacements requested explicitly by the user use a unique temporary file in the user profile directory, flush and synchronize it, then atomically replace only the user-owned destination.
- Symlink destinations are rejected.
- If the process is interrupted before publication, the previous profile remains intact. A partial temporary file may remain after a hard process termination; startup cleanup removes only matching restore temporaries older than 24 hours. Recent temporary files are preserved to avoid interfering with an active restore.
- Temporary files are cleaned up after ordinary success and failure.

## User workflow

1. Select either a bundled template or a saved user profile; the interface labels ownership explicitly.
2. Create a backup. Template snapshots and user-profile backups use their respective source directories.
3. Open **Restaurar**, select a backup and inspect the destination preview.
4. If the destination already exists, the interface asks for explicit confirmation before replacement. If it does not exist, the interface asks before creating it.
5. The restored profile appears under the user-owned profile list and can be loaded from that store.
6. A template with the same filename remains unchanged.

Backup filenames preserve the legacy format. Historical backups do not encode source ownership; the UI therefore describes the restore destination as a user profile and never claims the original source was a template or a saved profile.

## Compatibility and scope

Existing backup filenames remain readable. A legacy backup whose filename refers to a former \`configs/\` template now restores as a user-owned profile under \`runtime/profiles/\`. Existing backup data is not moved or deleted.

This change does not migrate paths to \`%LOCALAPPDATA%\\ECUProTune\`, delete old user data, apply calibrations, communicate with an ECU, or perform hardware writes. Manual Windows acceptance remains required.
