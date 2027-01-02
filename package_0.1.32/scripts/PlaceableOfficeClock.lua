-- Turns the clock hands to match the in-game time.
PlaceableOfficeClock = {}

function PlaceableOfficeClock.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeClock.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeClock#hourNode", "Hour hand")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeClock#minuteNode", "Minute hand")
end

function PlaceableOfficeClock.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "officeUpdateClock", PlaceableOfficeClock.officeUpdateClock)
end

function PlaceableOfficeClock.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeClock)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeClock)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeClock)
end

function PlaceableOfficeClock:onLoad(savegame)
    self.officeHourNode = self.xmlFile:getValue("placeable.officeClock#hourNode", nil, self.components, self.i3dMappings)
    self.officeMinuteNode = self.xmlFile:getValue("placeable.officeClock#minuteNode", nil, self.components, self.i3dMappings)
    self:officeUpdateClock()
end

function PlaceableOfficeClock:onFinalizePlacement()
    g_messageCenter:subscribe(MessageType.MINUTE_CHANGED, self.officeUpdateClock, self)
    self:officeUpdateClock()
end

function PlaceableOfficeClock:onDelete()
    g_messageCenter:unsubscribeAll(self)
end

function PlaceableOfficeClock:officeUpdateClock()
    local environment = g_currentMission ~= nil and g_currentMission.environment or nil
    if environment == nil or self.officeHourNode == nil or self.officeMinuteNode == nil then
        return
    end
    local hour, minute = environment.currentHour, environment.currentMinute
    setRotation(self.officeHourNode, 0, 0, -math.rad(((hour % 12) + minute / 60) * 30))
    setRotation(self.officeMinuteNode, 0, 0, -math.rad(minute * 6))
end
