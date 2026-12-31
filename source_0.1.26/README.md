# Furniture 0.1.26.0 (test version)

Built on 0.1.24.0 and contains all of it. Replaces 0.1.25.0, whose seven clean single pieces are gone (Stampy wanted three dirty, rusty sets).
Not tried in the game.

- oldBarriers: six barriers stood against each other, two flashing lamps
- beaconBox: crate of beacons and lamps, beacon bar, beacon on a tripod, cable
- conesAndSigns: cones, folding work sign (six wordings), red triangle, wide load board, marker boards, sandbags

Logo = the player's from The Contractor, else the generic badge; firm name on the signs, both under a thin layer of dirt.
Each set has one picture of its own (images/road/<set>.dds), painted by sets26.py from where each surface is.
PlaceableOfficeBeacon.lua: flashing, on/off prompt within 2 m, saved, multiplayer.

Build: unpack 0.1.24.0, `python3 sets26.py <folder>`, convert the three i3d files, `python3 test26.py` (paths at the top).
