-- Beacons and road lamps that flash. The lit pieces are in one group and take
-- turns, which makes a beacon seem to turn; its light turns along with them.
-- Whoever stands next to it can switch it on and off. That is saved and sent to
-- the other players.
PlaceableOfficeBeacon = {}
PlaceableOfficeBeacon.REACH = 2       -- metres
PlaceableOfficeBeacon.DISTANCE = 150  -- it stands still when the camera is further away

function PlaceableOfficeBeacon.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeBeacon.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeBeacon"
    schema:register(XMLValueType.NODE_INDEX, key .. "#flash", "Group with the lit pieces, which take turns")
    schema:register(XMLValueType.NODE_INDEX, key .. "#spin", "Group with the light, turned along with the lit pieces")
    schema:register(XMLValueType.INT, key .. "#frameMs", "How long each piece stays lit", 80)
    schema:register(XMLValueType.STRING, key .. "#name", "What the prompt calls it", "beacon")
end

function PlaceableOfficeBeacon.registerSavegameXMLPaths(schema, basePath)
    schema:register(XMLValueType.BOOL, basePath .. "#isOff", "It is switched off", false)
end

function PlaceableOfficeBeacon.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "setOfficeSwitch", PlaceableOfficeBeacon.setOfficeSwitch)
end

function PlaceableOfficeBeacon.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onFinalizePlacement", "onUpdate", "onDelete", "onReadStream", "onWriteStream" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableOfficeBeacon)
    end
end

function PlaceableOfficeBeacon:onLoad(savegame)
    self.officeBeaconIsOn = true
    if not self.isClient then
        return
    end
    local flash = self.xmlFile:getValue("placeable.officeBeacon#flash", nil, self.components, self.i3dMappings)
    if flash == nil then
        return
    end
    self.officeBeacon = { flash = flash, spin = self.xmlFile:getValue("placeable.officeBeacon#spin", nil, self.components, self.i3dMappings),
        ms = self.xmlFile:getValue("placeable.officeBeacon#frameMs", 80), name = self.xmlFile:getValue("placeable.officeBeacon#name", "beacon"),
        count = getNumOfChildren(flash), time = math.random(0, 1000), frame = 0, check = 0, isNear = true }
    for i = 0, self.officeBeacon.count - 1 do
        setVisibility(getChildAt(flash, i), i == 0)
    end
    PlaceableOfficeBeacon.showState(self)
end

function PlaceableOfficeBeacon:onFinalizePlacement()
    local beacon = self.officeBeacon
    if beacon ~= nil and beacon.switch == nil then
        beacon.switch = OfficeSwitch.new(self, PlaceableOfficeBeacon.REACH, function()
            return string.format("Switch the %s %s", beacon.name, self.officeBeaconIsOn and "off" or "on")
        end, function()
            self:setOfficeSwitch(not self.officeBeaconIsOn)
        end)
    end
end

function PlaceableOfficeBeacon:onDelete()
    local beacon = self.officeBeacon
    self.officeBeacon = nil
    if beacon ~= nil and beacon.switch ~= nil then
        beacon.switch:delete()
    end
end

function PlaceableOfficeBeacon:setOfficeSwitch(isOn, noEventSend)
    if isOn == self.officeBeaconIsOn then
        return
    end
    self.officeBeaconIsOn = isOn
    OfficeSwitchEvent.send(self, isOn, noEventSend)
    PlaceableOfficeBeacon.showState(self)
end

function PlaceableOfficeBeacon.showState(placeable)
    local beacon = placeable.officeBeacon
    if beacon == nil then
        return
    end
    setVisibility(beacon.flash, placeable.officeBeaconIsOn)
    if beacon.spin ~= nil then
        setVisibility(beacon.spin, placeable.officeBeaconIsOn)
    end
    if placeable.officeBeaconIsOn then
        placeable:raiseActive()
    end
end

function PlaceableOfficeBeacon:saveToXMLFile(xmlFile, key, usedModNames)
    if not self.officeBeaconIsOn then
        xmlFile:setValue(key .. "#isOff", true)
    end
end

function PlaceableOfficeBeacon:loadFromXMLFile(xmlFile, key)
    self.officeBeaconIsOn = not xmlFile:getValue(key .. "#isOff", false)
    PlaceableOfficeBeacon.showState(self)
end

function PlaceableOfficeBeacon:onWriteStream(streamId, connection)
    streamWriteBool(streamId, self.officeBeaconIsOn)
end

function PlaceableOfficeBeacon:onReadStream(streamId, connection)
    self.officeBeaconIsOn = streamReadBool(streamId)
    PlaceableOfficeBeacon.showState(self)
end

function PlaceableOfficeBeacon:onUpdate(dt)
    local beacon = self.officeBeacon
    if beacon == nil or not self.officeBeaconIsOn then
        return
    end
    self:raiseActive()
    beacon.check = beacon.check - dt
    if beacon.check <= 0 then
        beacon.check = 1000
        local camera = g_cameraManager ~= nil and g_cameraManager:getActiveCamera() or nil
        if camera ~= nil and camera ~= 0 then
            local x, y, z = getWorldTranslation(self.rootNode)
            local cx, cy, cz = getWorldTranslation(camera)
            beacon.isNear = (x - cx) ^ 2 + (y - cy) ^ 2 + (z - cz) ^ 2 < PlaceableOfficeBeacon.DISTANCE ^ 2
        end
    end
    if not beacon.isNear then
        return
    end
    beacon.time = (beacon.time + dt) % (beacon.ms * beacon.count)
    local frame = math.floor(beacon.time / beacon.ms)
    if frame ~= beacon.frame then
        setVisibility(getChildAt(beacon.flash, beacon.frame), false)
        setVisibility(getChildAt(beacon.flash, frame), true)
        beacon.frame = frame
    end
    if beacon.spin ~= nil then
        -- a light shines backwards along its own z axis
        setRotation(beacon.spin, 0, (beacon.time / (beacon.ms * beacon.count)) * 2 * math.pi + math.pi, 0)
    end
end
