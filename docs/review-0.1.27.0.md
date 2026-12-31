# Review branch: Furniture 0.1.27.0 (newest test build)

On top of `review/furniture-0.1.26.0`. Linear: CH-137, CH-133. Not accepted, not released, not merged. Not tried in the game.

- Test package: `FS25_TheContractorsFurniture.zip`, SHA-256 `cd7838ff68afb750fbaf32d706b5759dcbf04dfd0b2584b47ead61d59428c58c`
- Rollback: 0.1.26.0, SHA-256 `48899eb4f07e4f5ae75f2cebb75154047c81bce2a727e80d8973d35f6e68ecbf`
- Adds two wall screens for the Control Centre, `controlScreenLarge` (2.4 m) and `controlScreen` (2.0 m). Prices are suggestions. Without the Control Centre 0.1.6.0, or in multiplayer, they show The Contractor's job list.
- Compared with 0.1.26.0: 137 items, none lost, no saved choice lost. Existing files changed: `modDesc.xml` and `scripts/PlaceableOfficeBoard.lua`.
- `package_0.1.27/`: the package's own settings, scripts and menu files (0.1.26.0 is on its own branch). `source_0.1.27/`: the scripts that made the screens. Models and pictures stay out of the repository.

To test in the game: readable from the desks by day and night, flicker from far away, prompt and opening, a newly bought furnished office, save and reload, frame rate, a clean log.txt. Then the list in review-0.1.26.0.md.
