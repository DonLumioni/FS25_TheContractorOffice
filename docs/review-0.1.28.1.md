# Review branch: Furniture 0.1.28.1 (newest test build)

On top of `review/furniture-0.1.27.0`. Linear: CH-137, CH-133. Not accepted, not released, not merged. Not tried in the game.

- Test package: `FS25_TheContractorsFurniture.zip`, SHA-256 `ee602286c1812a7abb9cac315aa70701fd00f07241627587248332d4715065c9`
- 0.1.28.0, SHA-256 `ad151ad4ae4c309d07b3ff539f63aab08c79414cf96a282a0ba3219f8c4ed403`: adds `controlDesk`, `controlScreenHarvest`, `controlScreenCare`, `controlWallPanel` and `controlCarpet` for the open office. Prices are suggestions.
- 0.1.28.1 changes only `icon.dds` (the icon the owner approved) and the version number.
- Rollback: 0.1.27.0, SHA-256 `cd7838ff68afb750fbaf32d706b5759dcbf04dfd0b2584b47ead61d59428c58c`
- 0.1.28.0 compared with 0.1.27.0: 142 items instead of 137, none lost, no saved choice lost. Existing files changed: `modDesc.xml`, `PlaceableOfficeBoard.lua` and `PlaceableOfficeControl.lua`.
- `source_0.1.28/`: the scripts that made the new pieces. Models and in-game pictures stay out of the repository.

Use with Yard 0.3.16.0 and Control Centre 0.1.9.0. To test in the game: the screens read from the desk by day and night, prompts at wall and desk, walking round the desk, staff on the two chairs, the carpet's edge, save and reload, frame rate, a clean log.txt.
