# Profile-to-map editor integration

The tuning panel resolves the selected profile's explicit `map` field and loads that JSON map into the local numeric editor. Other JSON-looking strings in profile fields are ignored as map references.

The current profile schema permits one explicit map filename. If the referenced map contains more than one numeric table, the GUI refuses to guess which table should be edited. A future schema revision should add an explicit table identifier before multi-table maps are enabled in the editor.

Invalid or missing references are rejected, and the GUI displays a local error dialog. The map path is constrained to the maps directory.

This remains a local preview/edit workflow. Loading a profile or map does not apply calibration, communicate with an ECU, or write to hardware.
