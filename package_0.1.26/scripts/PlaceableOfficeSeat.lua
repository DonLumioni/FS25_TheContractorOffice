-- Seats for The Contractor's staff. Ozz's mod shows workers with nothing to do
-- sitting on its own seat markers. This makes a chair or a sofa count as such
-- markers, one for each place to sit: his mod then picks who sits where, poses
-- them, lets the player talk to them and choose who sits there, as it does with
-- its own. Nothing here runs without The Contractor.
PlaceableOfficeSeat = {}
-- How to sit, from The Contractor's wooden chair (hands on the thighs). The seat
-- leans back a little, so points given level with the floor are turned into it.
PlaceableOfficeSeat.LEAN = -5.873 -- degrees
PlaceableOfficeSeat.ANKLE = 0.008 -- m above the floor

function PlaceableOfficeSeat.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeSeat.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeSeats"
    schema:register(XMLValueType.FLOAT, key .. "#height", "Top of the cushion above the floor, in metres")
    schema:register(XMLValueType.FLOAT, key .. "#feet", "How far the feet are in front of the hips, in metres")
    schema:register(XMLValueType.STRING, key .. ".seat(?)#translation", "x z of the hips, in metres")
    schema:register(XMLValueType.FLOAT, key .. ".seat(?)#turn", "Which way they face, in degrees")
end

function PlaceableOfficeSeat.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "setOfficeSwitch", PlaceableOfficeSeat.setOfficeSwitch)
end

function PlaceableOfficeSeat.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onFinalizePlacement", "onReadStream", "onWriteStream", "onDelete" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableOfficeSeat)
    end
end

-- The Contractor's parts this needs, or nil without it or if they are not as expected.
function PlaceableOfficeSeat.getContractor()
    local tc = FS25_TheContractor
    if tc == nil or tc.PlaceableTCStandingSpot == nil or tc.PlaceableTCSeatSpot == nil or tc.TCIdleStaff == nil then
        return nil
    end
    if tc.PlaceableTCStandingSpot.KEY == nil or tc.PlaceableTCSeatSpot.KEY == nil or tc.PlaceableTCStandingSpot.newFilter == nil or tc.TCIdleStaff.getWanted == nil then
        return nil
    end
    return tc
end

-- The sitter's pose in the shape of The Contractor's TCSeatTypes.
function PlaceableOfficeSeat.getSeatType(height, feet)
    local lean = math.rad(PlaceableOfficeSeat.LEAN)
    local c, s = math.cos(lean), math.sin(lean)
    local y, z = PlaceableOfficeSeat.ANKLE - height, feet
    local footY, footZ = y * c + z * s, z * c - y * s
    return {
        collision = false,
        model = { pos = { 0, 0, 0 }, rot = { 0, 0, 0 } },
        seat = { pos = { 0, height, 0 }, rot = { PlaceableOfficeSeat.LEAN, 0, 0 } },
        skin = { pos = { 0, 0.0114, -0.104 }, rot = { -3.591, 0, 0 } },
        targets = {
            leftFoot = { pos = { 0.173, footY, footZ }, rot = { -PlaceableOfficeSeat.LEAN, 0, 0 } },
            rightFoot = { pos = { -0.173, footY, footZ }, rot = { -PlaceableOfficeSeat.LEAN, 0, 0 } },
            leftArm = { pos = { 0.13, 0.18, 0.29 }, rot = { -142.878, -65.401, 141.37 }, poseId = "wideFingers" },
            rightArm = { pos = { -0.13, 0.18, 0.29 }, rot = { -135.163, 70.182, -132.483 }, poseId = "wideFingers" },
        },
    }
end

function PlaceableOfficeSeat:onLoad(savegame)
    local data = { nodes = {}, staffIds = {}, isChosen = false }
    local root = self.xmlFile
    data.seatType = PlaceableOfficeSeat.getSeatType(root:getValue("placeable.officeSeats#height") or 0.47, root:getValue("placeable.officeSeats#feet") or 0.39)
    root:iterate("placeable.officeSeats.seat", function(_, key)
        local x, z = string.match(root:getValue(key .. "#translation") or "", "^(%S+) (%S+)$")
        if tonumber(x) ~= nil and tonumber(z) ~= nil then
            local node = createTransformGroup("officeSeat")
            link(self.rootNode, node)
            setTranslation(node, tonumber(x), 0, tonumber(z))
            setRotation(node, 0, math.rad(root:getValue(key .. "#turn") or 0), 0)
            table.insert(data.nodes, node)
        end
    end)
    self.officeSeats = data
end

-- Only a placed piece has seats, not the one under the cursor in the shop.
-- The first seat is the piece itself. Each further one is a stand-in that is the
-- piece in everything but where the sitter goes.
function PlaceableOfficeSeat:onFinalizePlacement()
    local tc = PlaceableOfficeSeat.getContractor()
    local data = self.officeSeats
    if tc == nil or data == nil or #data.nodes == 0 then
        return
    end
    local spotKey, seatKey = tc.PlaceableTCStandingSpot.KEY, tc.PlaceableTCSeatSpot.KEY
    -- without an area of its own, no outline is drawn around it in build mode
    local function newSpot(node)
        return { startNode = node, widthNode = node, heightNode = node, standNode = node, keepBlocker = true, isBlockerActive = false }
    end
    local function newSeat(node)
        return { typeKey = "office", seatType = data.seatType, node = node, isFinalized = true }
    end
    local first = data.nodes[1]
    local spot = newSpot(first)
    spot.filter = tc.PlaceableTCStandingSpot.newFilter(data.staffIds)
    data.spot = spot
    data.seat = newSeat(first)
    data.others = {}
    for i = 2, #data.nodes do
        local other = setmetatable({}, { __index = self })
        -- who may sit there is chosen for the whole sofa
        other[spotKey] = setmetatable(newSpot(data.nodes[i]), { __index = spot })
        other[seatKey] = newSeat(data.nodes[i])
        table.insert(data.others, other)
    end
    PlaceableOfficeSeat.showState(self)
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

function PlaceableOfficeSeat:onDelete()
    self.officeSeats = nil
end

-- The Contractor looks through the map's placeables for seats, one for each. For
-- the time it looks, the further seats of our sofas are in that list as well.
function PlaceableOfficeSeat.install(idleStaff)
    if idleStaff.officeSeatsGetWanted ~= nil then
        return
    end
    local getWanted = idleStaff.getWanted
    idleStaff.officeSeatsGetWanted = getWanted
    idleStaff.getWanted = function(...)
        local mission = g_currentMission
        local system = mission ~= nil and mission.placeableSystem or nil
        if system == nil then
            return getWanted(...)
        end
        local placeables = {}
        local hasOthers = false
        for _, placeable in ipairs(system.placeables) do
            table.insert(placeables, placeable)
            local data = placeable.officeSeats
            if data ~= nil and data.others ~= nil and PlaceableOfficeSeat.getIsUsed(placeable) then
                for _, other in ipairs(data.others) do
                    table.insert(placeables, other)
                    hasOthers = true
                end
            end
        end
        if not hasOthers then
            return getWanted(...)
        end
        mission.placeableSystem = setmetatable({ placeables = placeables }, { __index = system })
        local ok, wanted = pcall(getWanted, ...)
        mission.placeableSystem = system
        if not ok then
            idleStaff.getWanted = getWanted
            Logging.warning("The Contractor Office: only one seat of each sofa is used, The Contractor could not use the others: %s", tostring(wanted))
            return getWanted(...)
        end
        return wanted
    end
end

-- ---------- who may sit there ----------

function PlaceableOfficeSeat.getStaffIds(placeable)
    local data = placeable.officeSeats
    if data == nil then
        return {}
    end
    local filter = data.spot ~= nil and data.spot.filter or nil
    return filter ~= nil and filter.staffIds or data.staffIds
end

function PlaceableOfficeSeat.setStaffIds(placeable, staffIds)
    local data = placeable.officeSeats
    if data == nil then
        return
    end
    data.staffIds = staffIds
    local tc = PlaceableOfficeSeat.getContractor()
    if data.spot ~= nil and tc ~= nil then
        data.spot.filter = tc.PlaceableTCStandingSpot.newFilter(staffIds)
    end
end

function PlaceableOfficeSeat:onWriteStream(streamId, connection)
    local staffIds = PlaceableOfficeSeat.getStaffIds(self)
    streamWriteUInt16(streamId, #staffIds)
    for _, id in ipairs(staffIds) do
        streamWriteInt32(streamId, id)
    end
    streamWriteBool(streamId, self.officeSeats ~= nil and self.officeSeats.isChosen)
    streamWriteUInt8(streamId, OfficeSeats.getMode())
end

function PlaceableOfficeSeat:onReadStream(streamId, connection)
    local staffIds = {}
    for _ = 1, streamReadUInt16(streamId) do
        table.insert(staffIds, streamReadInt32(streamId))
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
end

function PlaceableOfficeSeat:saveToXMLFile(xmlFile, key, usedModNames)
    for i, id in ipairs(PlaceableOfficeSeat.getStaffIds(self)) do
        xmlFile:setInt(string.format("%s.staff(%d)#id", key, i - 1), id)
    end
    if self.officeSeats ~= nil and self.officeSeats.isChosen then
        xmlFile:setInt(key .. ".seating#chosen", 1)
    end
    if OfficeSeats.getMode() ~= OfficeSeats.ALL then
        xmlFile:setInt(key .. ".seating#mode", OfficeSeats.getMode())
    end
end

function PlaceableOfficeSeat:loadFromXMLFile(xmlFile, key)
    key = OfficeRename.getSavedKey(xmlFile, key)
    local staffIds = {}
    while true do
        local id = xmlFile:getInt(string.format("%s.staff(%d)#id", key, #staffIds))
        if id == nil then
            break
        end
        table.insert(staffIds, id)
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
end
