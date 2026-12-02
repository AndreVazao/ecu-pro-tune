# Windows user-data persistence audit and migration plan

**Audit date:** 2026-12-02  
**Audited base:** `main` at `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`  
**Status:** investigation and design only; no runtime path changes or file migration.

## 1. Executive conclusion

The current path layer derives both application resources and mutable application data from `PROJECT_ROOT`. This is not a safe long-term default for a Windows onedir installation: the installation directory may be read-only, replaced during upgrades, or removed during uninstall.

The candidate user-data root remains `%LOCALAPPDATA%\\ECUProTune`. It must not be activated until migration, rollback, permissions, backup and compatibility behavior are implemented and tested. This PR intentionally changes documentation only.

## 2. Inventory from main

| Data | Current path constant / owner | Current purpose | Mutability | Migration treatment |
|---|---|---|---|---|
| Bundled profile templates | `CONFIGS_DIR = PROJECT_ROOT/configs` | Shipped JSON templates, e.g. `stage1.json` | Treat as application resources; restore currently writes here | Keep read-only in install tree; do not migrate wholesale |
| Bundled demo maps | `MAPS_DIR = PROJECT_ROOT/maps` | Shipped map JSON, e.g. `stage1_map.json` | Read by profile/map workflows; PR #28/#32 add local map operations | Separate immutable defaults from user-created maps |
| Saved profiles | `PROFILES_DIR = PROJECT_ROOT/runtime/profiles` | `ProfileManager.save_profile/load_saved_profile` | User data | Migrate to LocalAppData, preserve names and bytes |
| Backups | `BACKUPS_DIR = PROJECT_ROOT/backups` | `RollbackManager.backup_profile/list_backups/restore_backup` | User data; restore currently targets CONFIGS_DIR | Move backup storage; redesign restore destination to user profile store, never overwrite shipped templates |
| Schedules | `SCHEDULE_FILE = PROJECT_ROOT/schedules.json` | `Scheduler` persistent schedule list | User data | Migrate; retain pending/executed state and IDs |
| Logs | `LOG_FILE = PROJECT_ROOT/runtime/ecu_pro_tune.log` | Rotating file handler in `src/core/logger.py` | Operational data | Move to LocalAppData; define retention/rotation and failure fallback |
| Auth path | `AUTH_FILE = PROJECT_ROOT/auth.json` | Constant declared; no use found in current code search | Unknown / apparently unused | Do not migrate or create until ownership and contents are defined |
| Runtime directory | `RUNTIME_DIR = PROJECT_ROOT/runtime` | Parent for profiles and logs | Mixed | Replace with dedicated user-data subdirectories |
| `getenv_path` helper | `src/utils/paths.py` | Environment path resolver | Currently no call sites found | Reuse only with explicit environment variable contract and validation |

`ensure_directories()` currently creates both resource-like directories and mutable directories under the project root. It must be split so a packaged install does not need write access to its resource directory.

## 3. Read/write ownership and current risks

- `ProfileManager` writes saved profiles using a fixed `.tmp` sibling and `replace()`; PR #30 proposes atomic collision-safe profile persistence but is not integrated.
- `RollbackManager` reads templates from `CONFIGS_DIR`, writes backups under `BACKUPS_DIR`, and restores backups into `CONFIGS_DIR`. That restore target is unsafe for a packaged installation because it mixes user changes with shipped resources. PR #27 hardens strict restore parsing; PR #34 hardens backup publication. Neither alone resolves destination ownership.
- `Scheduler` persists schedules in one root-level JSON file. Its write currently uses a fixed `.tmp` sibling and `replace()`; schedule data must move intact and retain backward compatibility.
- `setup_logger` writes a rotating log at `LOG_FILE`; logger startup depends on `ensure_directories()`.
- `ProfileManager` defaults saved profiles to `PROFILES_DIR`, while configuration templates remain in `CONFIGS_DIR`.
- The current paths module declares `AUTH_FILE` but the audited code search found no consumer. Treat it as unused, not as evidence of an implemented authentication store.
- PR #28/#32/#35 introduce or develop local map save/list/load flows on branches, not main. Their eventual user-created map storage must be included in the user-data root, while bundled demo maps remain resources.

## 4. Proposed target layout

Under `%LOCALAPPDATA%\\ECUProTune\\`:

```text
ECUProTune/
  profiles/       # user-created/saved profiles
  maps/           # user-created maps; bundled maps remain in install resources
  backups/        # backups of user-owned profiles and maps, with schema/version metadata
  scheduler/      # schedules.json
  logs/           # rotating application logs
  state/          # future small app state; no credentials unless designed separately
  migration/      # migration manifest, never source data
```

The exact folder names and schema version should be constants in one path module. Avoid placing user data inside the PyInstaller `_internal` tree or beside the executable.

## 5. Migration contract

1. **Discovery:** identify legacy locations without creating, deleting or modifying them. Support both source checkout paths and packaged-install paths where applicable.
2. **Preflight:** verify the LocalAppData root is writable, calculate source file inventory, sizes and SHA-256 hashes, and detect name collisions, symlinks, malformed JSON and partial files.
3. **Copy, never move:** copy user-owned files to a staging directory on the same target volume. Do not delete or rename source files during migration.
4. **Validate:** parse JSON with `strict_json_loads` where appropriate; validate expected top-level shapes and domain constraints. Verify copied hashes against source hashes.
5. **Publish:** atomically publish a versioned migration manifest only after every file validates. Use collision-safe publication and preserve any pre-existing destination.
6. **Fallback:** if any step fails, keep the old paths active for that launch, report the failure clearly, and leave source data untouched.
7. **Idempotency:** a second launch must recognize a completed migration and not duplicate, overwrite or re-import stale files.
8. **Compatibility:** retain read fallback for legacy paths for at least one transition release; writes go to the new location only after successful migration and explicit versioned activation.
9. **Recovery:** provide a documented rollback procedure that can switch back to legacy data without deleting either copy.
10. **Privacy:** logs and backups may contain profile names and configuration values; do not copy auth/secrets until an actual schema and threat model exist.

## 6. Required product decisions before implementation

- Is the target strictly `%LOCALAPPDATA%\\ECUProTune`, or should portable mode remain supported?
- Should user profiles/maps be isolated per Windows account (LocalAppData) or roam across devices (AppData/Roaming)? Default recommendation: LocalAppData.
- How should legacy profile files in `configs/` be treated: immutable shipped templates or user-overridden profiles? Recommendation: keep templates immutable and import user overrides into `profiles/` with explicit conflict reporting.
- Should backup restore target only user-owned profiles? Recommendation: yes; never overwrite packaged templates.
- What retention policy applies to backups and rotating logs? No deletion policy should be introduced implicitly.

## 7. Implementation and acceptance gates

- [ ] Add a platform-aware user-data path resolver with explicit portable-mode opt-in.
- [ ] Split immutable resource paths from mutable user-data paths.
- [ ] Migrate saved profiles, user maps, backups, schedules and logs independently.
- [ ] Change restore semantics to target user-owned data only.
- [ ] Add migration manifest with schema version, source, timestamp, file hashes and per-file outcomes.
- [ ] Test fresh install, upgrade from legacy tree, partial migration, locked files, read-only install, destination collision, malformed JSON, symlink/path traversal, interrupted process and repeat launch.
- [ ] Test Windows paths containing spaces, non-ASCII usernames and standard user permissions.
- [ ] Verify backup/restore round-trip and scheduler persistence across application restarts.
- [ ] Keep source files intact until the new location is validated and rollback window expires.
- [ ] Run Windows CI and manual acceptance on a real user Windows machine before release.

## 8. Scope and safety

This audit makes no code-path changes, does not create user data directories, does not migrate files, and does not change the main branch. It does not enable ECU communication, flashing, calibration writes or hardware operations.

The current main remains at `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`. PRs #27, #28, #30, #32, #34 and #35 remain separate work; their changes must be reconciled before the migration implementation is based on their final merged interfaces.
## 9. Follow-up code inspection — backup ownership mismatch (2026-12-02)

Inspection of `src/core/rollback_manager.py` on `main` and the current head of PR #27 confirms a functional ownership mismatch that must be resolved before migration:

- `ProfileManager` saves user-created profiles under `PROFILES_DIR` (`runtime/profiles`).
- `RollbackManager.backup_profile()` currently reads from `CONFIGS_DIR`, not `PROFILES_DIR`. Therefore it backs up a configuration/template file, not a profile saved through `ProfileManager`.
- `RollbackManager.restore_backup()` writes the backup back into `CONFIGS_DIR`. This can replace an application-shipped template with user-controlled backup content.
- PR #27 changes only JSON validation (`strict_json_loads`); it retains both `CONFIGS_DIR` source and destination behavior.
- PR #30 makes `ProfileManager.save_profile()` atomic, but does not change rollback ownership or connect profile backups to the saved-profile store.
- PR #34 hardens backup publication against same-second collisions and concurrent writers; it also retains `CONFIGS_DIR` as the backup source.
- Existing integration tests explicitly monkeypatch `CONFIGS_DIR` and assert that restore writes there. Those tests currently preserve the old behavior and must be redesigned alongside the ownership change.

### Required correction before LocalAppData migration

Treat user-saved profiles and bundled templates as separate data classes. The backup API should operate on an explicitly selected user-owned profile directory; restore should publish only into that same user-owned directory. Template files in `CONFIGS_DIR` must remain read-only to rollback operations. If legacy backups originated from `CONFIGS_DIR`, migration/restore must use an explicit compatibility path and must never silently overwrite a shipped template.

Add regression tests proving that:

1. a profile saved through `ProfileManager` can be backed up and restored;
2. restoring a backup does not modify any file under `CONFIGS_DIR`;
3. malformed/overflow JSON still leaves the existing user profile unchanged;
4. concurrent backup publication remains collision-safe;
5. legacy backup filenames are handled explicitly and safely, without implicit template replacement.

**Status:** confirmed by source inspection; correction not yet implemented. PR #27, #30 and #34 remain unmerged. No user files or runtime paths were changed.
