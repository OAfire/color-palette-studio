# Test cases

The automated checks use pytest, Flask's test client, and a temporary SQLite file.
Each API test receives an isolated database, while a restart test deliberately
reopens the same file to verify persistence.

| ID | Scenario | Expected result | Automated test |
| --- | --- | --- | --- |
| UI-01 | Open the home page | HTTP 200 and randomizer control is present | `test_home_page_loads` |
| PAL-01 | Save a valid palette | `201`; ID is an integer; color fields, positions and lock types are correct | `test_create_palette_returns_fields_and_types` |
| PAL-02 | List saved palettes | `200`; newest palette appears first | `test_list_palettes_returns_saved_items` |
| PAL-03 | Read an unknown palette | `404` and `palette_not_found` error | `test_unknown_palette_returns_404` |
| PAL-04 | Delete a palette | `204`; palette and child colors are removed | `test_delete_palette_removes_palette_and_color_rows` |
| PAL-05 | Restart the app against the same SQLite file | Previously saved palette remains available | `test_palette_is_persisted_after_app_restarts` |
| PAL-06 | Initialize a fresh non-test database | Four synthetic example palettes are seeded once | `test_new_database_gets_synthetic_demo_palettes_once` |
| VAL-01 | Submit missing/blank/too-long names, bad hex values, or too few colors | `400` or `422` with a stable error code | `test_create_palette_rejects_invalid_input` |
| VAL-02 | Submit invalid, duplicate, or out-of-range lock positions | `422` with `invalid_locked_positions` | `test_create_palette_rejects_invalid_input` |
| RND-01 | Randomize a palette of 3 to 8 colors | Correct count and uppercase six-digit hex values | `test_randomizer_returns_requested_number_of_hex_colors` |
| RND-02 | Randomize while some colors are locked | Locked colors are returned unchanged | `test_randomizer_keeps_locked_colors_unchanged` |
| RND-03 | Randomize with every color locked | Entire palette remains unchanged | `test_randomizer_keeps_entire_palette_when_all_colors_are_locked` |
| RND-04 | Submit invalid randomizer data | `422` with a stable validation error | `test_randomize_rejects_invalid_input` |

## Not covered yet

- Browser-level interaction tests and accessibility audits.
- Concurrent database writes, database outages, and network failures.
- User accounts, remote synchronization, and sharing palettes.
- Color-contrast accessibility scoring and expert review of perceived harmony.
- Performance/load testing and production deployment.
