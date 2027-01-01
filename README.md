# The Contractors Furniture (FS25)

> **Development status — 1 January 2027:** installed test package **0.1.30.0** (804 files; SHA-256 `4b71fb8cf40b2cbea5bc7eff4a2dda69a3d88aad0d1168d55812c6b2c7c7d5be`). [Review branch `review/furniture-0.1.30.0`](https://github.com/DonLumioni/FS25_TheContractorsFurniture/tree/review/furniture-0.1.30.0), commit `dc1122a222ff`. This is a development snapshot, not a release or game acceptance. The default-branch sources and release history below remain historical until promoted. 

![Logo](docs/logo.png)

Office, meeting room, staff room, kitchen and washroom furniture for Farming Simulator 25 (PC): 66 items in one construction tab, **The Contractors Furniture**. It was called The Contractor Office until 0.1.22.0. It is a compatible add-on for The Contractor by Ozz, released with his OK. It does not modify or include that mod. Publisher: DonLumioni.

**Version 0.1.22.0, still in development.** New buildings, such as main offices and a chill-out building, are in [The Contractors Yard](https://github.com/DonLumioni/FS25_TheContractorsYard).

![Boardroom](docs/screens/1_boardroom.jpg)

![Computer desk with live monitors](docs/screens/7_computer_desk.jpg)

![Staff room](docs/screens/4_staff_room.jpg)

## Install

Download `FS25_TheContractorsFurniture.zip` from the [releases page](https://github.com/DonLumioni/FS25_TheContractorsFurniture/releases) and copy it into your FS25 `mods` folder. Don't unzip or rename it.

If you had The Contractor Office: back up your save, delete the old `FS25_TheContractorOffice.zip`, and switch on The Contractors Furniture in your save. The mod finds the items you placed under the old name (`scripts/OfficeRename.lua`). Check that everything is there before you save.

## Buildings and clothes

- **[The Contractors Yard](https://github.com/DonLumioni/FS25_TheContractorsYard)** has two main offices and a chill-out building. With both mods on, a building can come with its furniture from this mod.
- **[The Contractor Wardrobe](https://github.com/DonLumioni/FS25_TheContractorsWardrobe)** has branded workwear.

Neither is required. Offices you placed with an earlier version of this mod stay where they are: they are still in it, only no longer in its shop.

![Lounge and log burner](docs/screens/15_lounge_and_log_burner.jpg)

## It uses your own game

With The Contractor installed, the office shows your own company:

- **Your logo** on the company sign, computers, wall clock, hi-vis jackets, mugs and coasters. If you haven't set one, a generic "Farm Contractors" badge is used.
- **Your company name** on the contracting award, the trophy cabinet plaque and the mechanic's report.
- **Your jobs**, with the day each is due and who is on it, on the freestanding whiteboard, the wall job board (a sticky note for each job, a column for each day) and the computer desk.
- **Your supplies** in stock on the supplies screen and the computer desk.
- **Your workshop stores** on the storekeeper's screen and the computer desk: consumables and spare parts for Advanced Damage System, if you use it.
- **Your finances and overheads** on the two monitors of the finance desk.
- **Desk computers and the laptop** show all of these in turn, changing every five minutes.
- **Your staff** on the locker name tags: the first three permanent workers. A tag stays blank if you have fewer. The staff profile sideboard has a card with a photo and ratings for each of them, the holiday and training planner shows who is away, and the certificates wall shows what they have earned.
- **Staff take a seat** on the mod's chairs and sofas.

These work with or without it:

- **Your land** is highlighted on the wall map and the map tables, and changes when you buy or sell. Every field has its number: a green label if you own it, a cream one if you don't.
- **The game's weather** is on the weather screen (today) and the wall television (the days ahead).
- **The clock** shows game time.
- **The televisions** have channels: farm photos that take turns, the forecast, farming today and your own pictures.

![Field numbers on the maps, example](docs/map_numbers.png)

![Finance desk](docs/screens/8_finance_desk.jpg)

![Job board](docs/screens/10_job_board.jpg)

![Boardroom table in use](docs/screens/2_boardroom_table.jpg)

![Trophy cabinet](docs/screens/3_trophy_cabinet.jpg)

![Pool table and cue stand](docs/screens/5_pool_table.jpg)

![Staff lockers](docs/screens/6_staff_lockers.jpg)

![Contracting award](docs/screens/9_contracting_award.jpg)

![Chesterfields](docs/chesterfield.png)

The pictures are computer renders of the mod's models, not in-game screenshots, with made-up company, staff, jobs and figures. The floor is not part of the mod. Sofas, wooden furniture, kitchen units, the pool table and the cue stand have colour choices.

## Things you can use

Walk up to an item with a floating icon and press the key shown:

- **Change clothes** at the staff lockers, coat pegs or coat stand. They open the game's own wardrobe.
- **Open the workshop** at the machine key board, with all your farm's machines in it, wherever they are parked. With Advanced Damage System and a workshop of your own, it opens that mod's workshop management instead.
- **Start the tractor** on the contracting award: it starts, revs twice and stops, with the game's own engine sound. In multiplayer only the person who pressed the key hears it.
- **Workshop tab**: the same workshop list is also a tab in the shop menu.
- **Change the TV channel**: each press goes to the next channel, then off. For the channel "Your own pictures", put .png or .dds files in `modSettings/FS25_TheContractorsFurniture/tv` in your FarmingSimulator2025 folder. The mod makes that folder. It shows up to 60 pictures, and in multiplayer each player sees their own.
- **Make a brew** at the coffee machine or the range cooker.
- **Light the log burner** and put it out again.
- **Listen to the radio**: the game's own radio plays from the set on the desk.

![Waxed jacket, range cooker and radio](docs/screens/16_jackets_cooker_radio.jpg)

## Known limitations

- Desk-height items (computer, laptop, radio) may not be placeable over a desk; untested.
- Appliances other than the ones above do not work.
- Names on the noticeboard and paperwork are made up.
- The live lists read The Contractor's own data. If a new version of that mod changes it, a board shows a message until this mod is updated.

## Version history

- 0.1.22.0: renamed The Contractors Furniture, including the zip, and old saves find their items; the ten buildings are no longer in this mod's shop, and the ones already placed stay (the chill-out building is now sold by The Contractors Yard, the other nine are on hold); the log burner also smokes from the Yard's chill-out building.
- 0.1.21.0: a TV channel for your own pictures.
- 0.1.20.0: realistic waxed jacket on the coat stand and pegs; make a brew on the range cooker; TV channels with rotating photos; lamps that glow when the lights are on; backs on the boards, clock and pictures; radio remade.
- 0.1.19.0: a tidier shop with 76 items. The ones taken out are still in the mod, so anything already placed stays. One door sign with a choice of wording.
- 0.1.18.0: log burner on and off, with sound; make a brew at the coffee machine; certificates wall; dartboard.
- 0.1.16.0 and 0.1.17.0: holiday and training planner, clocking-in machine, boot room, coat pegs, boot drier, tyre tables, picnic bench and yard sign.
- 0.1.15.0: chill-out building, log burner and staff profile sideboard; sharper textures.
- 0.1.11.0 to 0.1.14.0: furnished offices, open-plan offices, wall finishes, staff on the chairs and sofas, working radio, workshop tab.
- 0.1.10.0: the desk computers and the laptop change every five minutes between live lists from The Contractor.
- 0.1.9.5 to 0.1.9.9: real jobs on the whiteboard and the wall job board; new supplies screen, storekeeper's screen, computer desk with three monitors and finance desk with two; television pictures change every hour; plaque higher and with swirls on the contracting award; trophy cabinet with another shelf, a forage harvester, a baler, a combine and a direct seeder.
- 0.1.9.4: floating icons at the furniture you can use; the tractor on the contracting award starts up.
- 0.1.9.0 to 0.1.9.3: change clothes at the lockers and other clothes furniture; workshop shortcut at the machine key board.
- 0.1.8.1: field numbers on all the maps; real staff names on the lockers; papers on the boardroom table no longer flicker.
- 0.1.8.0: realistic pool table with numbered balls and a choice of green, blue or red cloth; new pool cue stand.
- 0.1.7.0: printed door signs; oval boardroom table in use, with mugs, papers and a live map; weather screen shows today only.
- 0.1.6.0: the game's own weather on the weather screen and wall television; your logo on the mugs; new trophy cabinet.
- 0.1.5.0: detailed tractor on the contracting award.
- 0.1.4.0: "Our farmland" key on the maps; contracting award with a plaque for your company.
- 0.1.3.0: your logo on the computers, clock and jackets; owned farmland highlighted on the maps.
- 0.1.2.0: generic badge when you have no logo of your own.
- 0.1.1.0: company sign shows your logo from The Contractor.
- 0.1.0.0: first development release as an add-on for The Contractor. Same content as 1.0.0.0, renumbered.
- 1.0.0.0: first release. Same content as 0.0.13.0.
- 0.0.13.0: pictures, screens, signs, photos, the clock face and the maps turned the right way up; blank job card filled.
- 0.0.12.0: panelled and brick walls with windows and opening doors, painted versions of the old dividers, country kitchen with dresser and range, remade desk, meeting, staff room, washroom and safety items, key rack, lockers, PPE station, new work trousers and boot rack and a plain toilet, in-game map on the map tables.
- 0.0.11.0: new bookcase, rug, coat stand, plant and trophy cabinet; framed photographs; company sign.
- 0.0.10.0: partner's desks, captain's chair, filing cabinet and L-shaped Chesterfield remade; new oval boardroom table; choice of wood.
- 0.0.9.0: armchair and 2 and 3 seat sofas remade as worn leather Chesterfields, six leather colours.
- 0.0.8.0: fabric colours for sofas and armchair, cupboard and worktop colours for kitchen units, one construction tab.
- 0.0.7.0: removed ceiling light, floor lamp, desk lamp and toilet light; new logo.
- 0.0.6.0: oak texture, field outlines on the wall map.
- 0.0.5.0: toilet room with door, game-time clock, map of the current farm.
- 0.0.4.0 (first called 0.3.0.0): 73 items in six construction tabs, including all 44 from the brief.
- 0.0.3.0: two test tables with binary models; collision and selection confirmed.

## Building from source

The scripts need Python with Pillow and NumPy, and GIANTS' `i3dConverter.exe` (from the FS25 Blender exporter download; not included here). Each version is layered on the converted models of the one before, in this order: `build.py`, `proto.py` (0.0.5.0), `upd.py` with `wood.py` (0.0.6.0), `logo.py` and `update.py` (0.0.7.0), `colours.py` (0.0.8.0), `chesterfield_build.py` with `chesterfield.py` (0.0.9.0), `models_0.0.12`, `source_0.1.8`, `source_0.1.9`, `source_0.1.10`, `source_0.1.20`, `source_0.1.22`. They are here for reference: they use helpers and photos from earlier build folders, so they will not run from this repository unchanged. The Lua scripts in the finished mod are in `source_0.1.8/scripts`, `source_0.1.9`, `source_0.1.10`, `source_0.1.20` and `source_0.1.22`; the newest folder has the current one.

## Assets and licensing

The models are generated by the scripts in this repository. No third-party mod assets are included. The photographs were supplied by the author. The John Deere and Massey Ferguson logos on two jackets belong to their owners and are used on the author's statement that both have approved it.

## Catalogue

![All items](docs/items_0.1.22.png)

| Item | Price |
|---|---|
| Door sign | €15 |
| Log burner | €850 |
| Staff profile sideboard | €750 |
| Holiday and training planner | €180 |
| Clocking-in machine | €260 |
| Coat pegs and boot bench | €240 |
| Warm air boot drier | €220 |
| Tractor tyre table, large | €140 |
| Tractor tyre table, small | €110 |
| Picnic bench | €160 |
| Company yard sign | €420 |
| Certificates wall | €160 |
| Dartboard | €90 |
| Partner's desk with computer | €1100 |
| Captain's chair | €350 |
| Filing cabinet | €300 |
| Library bookcase | €650 |
| Printer and stand | €90 |
| Waste bin | €10 |
| Radio base station, desk height | €120 |
| Machine key board | €40 |
| Round conference table with map | €1000 |
| Oval boardroom table, in use | €2600 |
| Eight-seat table with map | €500 |
| Meeting room chair | €75 |
| Whiteboard with your jobs | €120 |
| Wall-mounted television | €250 |
| Wall map of this farm area | €50 |
| Job board with your jobs | €90 |
| Large computer desk, three monitors | €1450 |
| Finance desk, two monitors | €1250 |
| Supplies dashboard | €350 |
| Workshop stores dashboard | €350 |
| Chesterfield sofa, L-shaped | €1500 |
| Chesterfield sofa, 2 seat | €700 |
| Chesterfield sofa, 3 seat | €950 |
| Chesterfield armchair | €450 |
| Coffee table | €80 |
| Television stand | €100 |
| Pool table | €600 |
| Pool cue stand | €120 |
| Persian rug | €400 |
| Staff lockers | €220 |
| Fitted kitchen | €1800 |
| Coffee machine and cabinet | €150 |
| Water cooler | €90 |
| Dining table | €200 |
| Dining chair | €40 |
| Plant in a brass pot | €90 |
| Wall clock (game time) | €15 |
| Coat stand with wax jacket | €120 |
| Farm photographs, row of three | €120 |
| Harvest photograph, large | €180 |
| Company sign, your logo | €200 |
| Fire extinguisher | €20 |
| First aid cabinet | €25 |
| Trophy cabinet | €550 |
| Contracting award with model tractor | €50 |
| Toilet room with door | €900 |
| Washbasin with mirror | €180 |
| Country dresser | €620 |
| Country drawer unit | €240 |
| Range cooker | €1400 |
| Butler sink unit | €380 |
| Cream fridge freezer | €450 |
| Toilet | €150 |
