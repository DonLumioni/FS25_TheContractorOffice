"""Furniture 0.1.22.1 -> 0.1.23.0: the option for staff seating. seating.py <unpacked 0.1.22.1> [OfficeSeats.lua]"""
import sys, shutil, os
M = sys.argv[1]
if len(sys.argv) > 2: shutil.copy(sys.argv[2], f"{M}/scripts/OfficeSeats.lua")
def edit(f, pairs):
    t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")
    for a, b in pairs: assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t)
edit(f"{M}/modDesc.xml", [
 ("<version>0.1.22.1</version>", "<version>0.1.23.0</version>"),
 ('    </actions>\n', '        <action name="OFFICE_SEAT_CHOOSE" category="ONFOOT" axisType="HALF" ignoreComboMask="false"/>\n    </actions>\n'),
 ('    </inputBinding>\n', '        <actionBinding action="OFFICE_SEAT_CHOOSE"><binding device="KB_MOUSE_DEFAULT" input="KEY_lshift KEY_j"/></actionBinding>\n    </inputBinding>\n'),
 ('    </l10n>\n', '        <text name="input_OFFICE_SEAT_CHOOSE"><en>Office seats: staff may sit here, on or off</en></text>\n    </l10n>\n'),
 ('        <sourceFile filename="scripts/OfficeWorkshopTab.lua"/>\n', '        <sourceFile filename="scripts/OfficeWorkshopTab.lua"/>\n        <sourceFile filename="scripts/OfficeSeats.lua"/>\n')])
edit(f"{M}/scripts/PlaceableOfficeSeat.lua", [
 ('function PlaceableOfficeSeat.registerEventListeners(', '''function PlaceableOfficeSeat.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "setOfficeSwitch", PlaceableOfficeSeat.setOfficeSwitch)
end

function PlaceableOfficeSeat.registerEventListeners('''),
 ('local data = { nodes = {}, staffIds = {} }', 'local data = { nodes = {}, staffIds = {}, isChosen = false }'),
 ('''    self[spotKey] = spot
    self[seatKey] = newSeat(first)
    data.spot = spot
''', '''    data.spot = spot
    data.seat = newSeat(first)
'''),
 ('''    PlaceableOfficeSeat.install(tc.TCIdleStaff)
end
''', '''    PlaceableOfficeSeat.showState(self)
    PlaceableOfficeSeat.install(tc.TCIdleStaff)
end

-- ---------- on or off ----------

-- May staff sit here now? Goes by the option in the settings, see OfficeSeats.lua.
function PlaceableOfficeSeat.getIsUsed(placeable)
    local mode = OfficeSeats.getMode()
    return mode == OfficeSeats.ALL or (mode == OfficeSeats.CHOSEN and placeable.officeSeats.isChosen)
end

-- A seat that is off is not a seat to The Contractor. Who may sit there is kept in
-- data.spot, for when it is switched on again.
function PlaceableOfficeSeat.showState(placeable)
    local tc = PlaceableOfficeSeat.getContractor()
    local data = placeable.officeSeats
    if tc == nil or data == nil or data.spot == nil then
        return
    end
    local isUsed = PlaceableOfficeSeat.getIsUsed(placeable)
    placeable[tc.PlaceableTCStandingSpot.KEY] = isUsed and data.spot or nil
    placeable[tc.PlaceableTCSeatSpot.KEY] = isUsed and data.seat or nil
end

-- Chosen by the player, or not. The same call and message as for the fire.
function PlaceableOfficeSeat:setOfficeSwitch(isChosen, noEventSend)
    local data = self.officeSeats
    if data == nil or data.isChosen == isChosen then
        return
    end
    data.isChosen = isChosen
    PlaceableOfficeSeat.showState(self)
    OfficeSwitchEvent.send(self, isChosen, noEventSend)
end
'''),
 ('if data ~= nil and data.others ~= nil then\n', 'if data ~= nil and data.others ~= nil and PlaceableOfficeSeat.getIsUsed(placeable) then\n'),
 ('''        streamWriteInt32(streamId, id)
    end
''', '''        streamWriteInt32(streamId, id)
    end
    streamWriteBool(streamId, self.officeSeats ~= nil and self.officeSeats.isChosen)
    streamWriteUInt8(streamId, OfficeSeats.getMode())
'''),
 ('''        table.insert(staffIds, streamReadInt32(streamId))
    end
    PlaceableOfficeSeat.setStaffIds(self, staffIds)
''', '''        table.insert(staffIds, streamReadInt32(streamId))
    end
    PlaceableOfficeSeat.setStaffIds(self, staffIds)
    local isChosen = streamReadBool(streamId)
    local mode = streamReadUInt8(streamId)
    if self.officeSeats ~= nil then
        self.officeSeats.isChosen = isChosen
        PlaceableOfficeSeat.showState(self)
    end
    if mode ~= OfficeSeats.getMode() then
        OfficeSeats.applyMode(mode)
    end
'''),
 ('''key, i - 1), id)
    end
''', '''key, i - 1), id)
    end
    if self.officeSeats ~= nil and self.officeSeats.isChosen then
        xmlFile:setInt(key .. ".seating#chosen", 1)
    end
    if OfficeSeats.getMode() ~= OfficeSeats.ALL then
        xmlFile:setInt(key .. ".seating#mode", OfficeSeats.getMode())
    end
'''),
 ('''        table.insert(staffIds, id)
    end
    PlaceableOfficeSeat.setStaffIds(self, staffIds)
''', '''        table.insert(staffIds, id)
    end
    PlaceableOfficeSeat.setStaffIds(self, staffIds)
    if self.officeSeats ~= nil then
        self.officeSeats.isChosen = xmlFile:getInt(key .. ".seating#chosen") == 1
        PlaceableOfficeSeat.showState(self)
    end
    local mode = xmlFile:getInt(key .. ".seating#mode")
    if mode ~= nil and mode ~= OfficeSeats.getMode() then
        OfficeSeats.applyMode(mode)
    end
'''),
])
