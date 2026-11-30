# Explicit Profile Map Resolution

The ECUManager now offers `resolve_profile_map(profile_filename)` for deterministic, local-only map resolution.

- A profile must contain exactly one explicit JSON map filename reference (excluding `Profile_Name`).
- Embedded numeric profile parameters are not mistaken for ECU map tables.
- The referenced file must be inside the configured maps directory and contain at least one finite numeric array.
- Missing, invalid, or ambiguous references raise an error instead of guessing.
- This is local file validation only; it does not apply tuning or communicate with an ECU.

The existing `list_numeric_arrays` API remains unchanged for compatibility. GUI integration is a separate follow-up.
