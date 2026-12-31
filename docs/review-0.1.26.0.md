# Review branch: Furniture 0.1.26.0 (test build)

Source for the 0.1.26.0 test package, laid over `main` (0.1.22.0, the released version). Linear: CH-137. Not accepted, not released, not tried in the game yet.

- Test package: `FS25_TheContractorsFurniture.zip`, SHA-256 `48899eb4f07e4f5ae75f2cebb75154047c81bce2a727e80d8973d35f6e68ecbf`
- Rollback: release v0.1.22.0, SHA-256 `d04dbe93bd4007e7575bf0928b6e002ec22724d07b6018b927d7c844efb71cc7`

## What is here
- `package_0.1.26/`: the package's own `modDesc.xml`, scripts, piece settings and menu files, byte for byte. `SHA256SUMS` lists all 769 files of the package.
- `source_0.1.22.1/`: 46 plain pieces get their own type, which ends the log warnings about missing areas.
- `source_0.1.23/`: the setting for where staff sit.
- `source_0.1.24/`: shelving for ADS supplies. `shelf40.py` also needs `build40.py` and the drawing kit in the Yard's `source/workshops/`.
- `source_0.1.26/`: three worn sets (barriers, box of lights, cones and signs). 0.1.25.0 was dropped.

Models (`.i3d`, `.shapes`), pictures (`.dds`) and sounds stay out of the repository, as before, so a package cannot be built from this branch alone. The kept test zip is needed for those.

## Checked outside the game
- The zip opens without errors; every settings file and script reads without errors; every model, picture and icon that is named exists.
- All 130 items of 0.1.22.0 are still there, with the same file names and saved choices, including the hidden ones. Five are new: adsShelf, adsShelfOak, oldBarriers, beaconBox, conesAndSigns.
- `scripts/OfficeRename.lua`, which finds items from saves made under the old zip name, is unchanged since 0.1.22.0.

## Still to test in the game
- An old save from The Contractor Office, and one from 0.1.22.0: everything still in place after loading, saving and loading again.
- The new sets: glow, flashing, on/off prompt, dirt over the logo.
- The shelving with ADS, the staff seating setting, and a clean log.txt.
