# Review branch: Furniture 0.1.28.2 (newest test build)

On top of `review/furniture-0.1.28.1`. Linear: CH-137. Not accepted, not released, not merged. Not tried in the game.

- Test package: `FS25_TheContractorsFurniture.zip`, SHA-256 `e906d25d06ade0adc53b8fce9929d38ffe56de97a121e47f2fe0870c86c8d9e8`
- Rollback: 0.1.28.1, SHA-256 `ee602286c1812a7abb9cac315aa70701fd00f07241627587248332d4715065c9`
- Fixes a player's report: the shop's Workshop tab uses our own icon when Advanced Damage System no longer has its picture, and colour choices added by another colour mod are no longer offered, because there are no pictures for them.
- Changed files: `modDesc.xml` (version only), `OfficeWorkshopTab.lua` and `PlaceableOfficeColour.lua`.
- `source_0.1.28/tfix.py` is the builder's check of both fixes, `fix.py` made the changes.

Use with Yard 0.3.16.1 and Control Centre 0.1.9.0. To test in the game: with the newest Advanced Damage System the Workshop tab has an icon; with FS25_unlimitedColorConfigurations only our own choices are offered; an existing save keeps its colours; no missing-picture lines in log.txt. Then the list in review-0.1.28.1.md.
