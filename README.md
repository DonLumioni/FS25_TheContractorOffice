# FS25_ContractorOfficeFurniture

Contractor office furniture for Farming Simulator 25 (PC), by DonLumioni. A standalone, decorative placeable pack to use alongside The Contractor mod by Ozz, which is not modified or included.

## Status: test version 0.0.3.0

Two test briefing tables (solid and no collision), 3.6 x 1.2 x 0.75 m.

**Confirmed working in game** (owner's test of 0.0.3.0): the fix for collision and table selection.

**Not yet tested:** wooden chairs pushed in close, save and reload.

## Install
Copy `FS25_ContractorOfficeFurniture.zip` into the FS25 `mods` folder without unzipping it.

## Build
`python3 build.py` (needs Python 3 and Pillow) generates the mod folder and ZIP, using the binary models in `i3d_binary/`.

FS25 needs binary models (`.i3d.shapes`) for collision to work. After changing geometry, run the build, copy GIANTS' `i3dConverter.exe` (from the Blender Exporter download, not included here) and `convert_tables.bat` into the generated mod folder, run the batch file, then replace the files in `i3d_binary/` and build again.

## Known limitations
- Seat markers belong to The Contractor and may be hard to select for removal inside a building.
- Models and store pictures are plain placeholders.
