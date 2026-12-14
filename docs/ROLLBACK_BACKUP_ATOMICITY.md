# Atomic backup publication

The backup writer snapshots the profile bytes and writes them to a uniquely named
temporary file in the backup directory. It flushes and synchronizes the temporary
file before publishing the completed backup through a hard link.

The hard-link publication is an atomic create-if-absent operation on supported
local filesystems. It prevents a concurrent writer from replacing an existing
backup. If a candidate filename is claimed between selection and publication,
the writer retries with the next timestamp suffix.

Temporary files are removed on success and failure. Broken symlinks are treated
as occupied destinations when selecting names.

## Restore publication

- A new profile is published through hard-link create-if-absent semantics; an existing profile cannot be silently replaced.
- An explicit overwrite request writes a unique temporary file in the destination directory, flushes and synchronizes it, then uses atomic replacement.
- If the process terminates before publication, the previous profile remains intact. A temporary file may remain after a hard termination; startup cleanup removes only restore temporary files older than 24 hours.
- A failed ordinary publication cleans its temporary file and preserves the previous destination.

## Failure behavior

- A source read or temporary-file write failure produces no published backup.
- A publication error is raised to the caller; the temporary file is cleaned up.
- If the filesystem does not support hard links, create-if-absent publication fails safely rather than falling back to an overwrite-prone rename.
- Backup contents are copied as bytes to preserve the original file exactly.

## Scope and validation

This protects local profile backups only. It does not validate ECU calibration
content, apply maps, communicate with an ECU, or perform hardware operations.

Regression coverage includes simultaneous same-second backup creation, simulated
destination collisions, explicit overwrite confirmation, concurrent restore
collisions, interrupted atomic replacement and temporary-file cleanup. CI runs
on Windows; this is not yet a manual installation or filesystem-compatibility
test on the user's PC.
