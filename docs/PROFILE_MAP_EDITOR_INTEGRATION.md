# Profile-to-map editor integration

The tuning panel now resolves the selected profile's explicit JSON map reference and loads that map into the local numeric editor. It no longer selects the first numeric array found in the profile.

The current profile schema permits one explicit map filename. If the referenced map contains more than one numeric table, the GUI refuses to guess which table should be edited. A future schema revision should add an explicit table identifier before multi-table maps are enabled in the editor.

This remains a local preview/edit workflow. Loading a profile or map does not apply calibration, communicate with an ECU, or write to hardware.
