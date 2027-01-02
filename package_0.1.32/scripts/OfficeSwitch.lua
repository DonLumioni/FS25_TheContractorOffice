-- What the fire and the coffee cabinet share: a prompt for whoever stands next to
-- the item, its marker that turns to the player, and the message that tells the
-- other players that it was used.
OfficeSwitch = {}
local OfficeSwitch_mt = Class(OfficeSwitch)
OfficeSwitch.MARKER_DISTANCE = 30   -- metres

-- Turns the markers of a placeable to the camera. The game shows and hides them.
function OfficeSwitch.turnMarkers(placeable)
    local spec = placeable.spec_triggerMarkers
    local camera = g_cameraManager ~= nil and g_cameraManager:getActiveCamera() or nil
    if spec == nil or spec.triggerMarkers == nil or camera == nil or camera == 0 then
        return
    end
    local cx, _, cz = getWorldTranslation(camera)
    for _, marker in ipairs(spec.triggerMarkers) do
        if marker.node ~= nil and marker.i3dFilename ~= nil and marker.node ~= placeable.rootNode then
            local x, _, z = getWorldTranslation(marker.node)
            local distance = MathUtil.vector2Length(cx - x, cz - z)
            if distance > 0.05 and distance < OfficeSwitch.MARKER_DISTANCE then
                local dx, _, dz = worldDirectionToLocal(getParent(marker.node), cx - x, 0, cz - z)
                setRotation(marker.node, 0, math.atan2(dx, dz), 0)
            end
        end
    end
end

-- getText gives the prompt, or nil while there is nothing to do; press does it.
-- onWatch, if the item sets it, is called on every frame.
function OfficeSwitch.new(placeable, reach, getText, press)
    local self = setmetatable({}, OfficeSwitch_mt)
    self.placeable, self.reach, self.getText, self.press = placeable, reach, getText, press
    self.activateText = getText() or ""
    self.isNear = false
    -- apart from the prompt, whose own update the game only calls while it shows
    self.watcher = { update = function()
        self:watch()
    end }
    g_currentMission:addUpdateable(self.watcher)
    return self
end

function OfficeSwitch:delete()
    g_currentMission:removeUpdateable(self.watcher)
    g_currentMission.activatableObjectsSystem:removeActivatable(self)
end

-- From the player to the item in metres, huge without a player on foot.
function OfficeSwitch:getPlayerDistance()
    local player = g_localPlayer
    if player == nil or player:getIsInVehicle() or self.placeable.rootNode == nil then
        return math.huge
    end
    local px, py, pz = getWorldTranslation(player.rootNode)
    local x, y, z = getWorldTranslation(self.placeable.rootNode)
    if math.abs(py - y) > 3 then
        return math.huge
    end
    return MathUtil.vector2Length(px - x, pz - z)
end

function OfficeSwitch:watch()
    OfficeSwitch.turnMarkers(self.placeable)
    if self.onWatch ~= nil then
        self.onWatch()
    end
    local text = self.getText()
    local isNear = text ~= nil and self:getPlayerDistance() < self.reach
    self.activateText = text or self.activateText
    if isNear ~= self.isNear then
        self.isNear = isNear
        if isNear then
            g_currentMission.activatableObjectsSystem:addActivatable(self)
        else
            g_currentMission.activatableObjectsSystem:removeActivatable(self)
        end
    end
end

function OfficeSwitch:getIsActivatable()
    return self.getText() ~= nil and self:getPlayerDistance() < self.reach
end

function OfficeSwitch:getDistance(x, y, z)
    return self:getPlayerDistance()
end

function OfficeSwitch:run()
    self.press()
end

-- ---------- the message ----------

OfficeSwitchEvent = {}
local OfficeSwitchEvent_mt = Class(OfficeSwitchEvent, Event)
InitEventClass(OfficeSwitchEvent, "OfficeSwitchEvent")

function OfficeSwitchEvent.emptyNew()
    return Event.new(OfficeSwitchEvent_mt)
end

function OfficeSwitchEvent.new(placeable, isOn)
    local self = OfficeSwitchEvent.emptyNew()
    self.placeable = placeable
    self.isOn = isOn
    return self
end

function OfficeSwitchEvent:readStream(streamId, connection)
    self.placeable = NetworkUtil.readNodeObject(streamId)
    self.isOn = streamReadBool(streamId)
    self:run(connection)
end

function OfficeSwitchEvent:writeStream(streamId, connection)
    NetworkUtil.writeNodeObject(streamId, self.placeable)
    streamWriteBool(streamId, self.isOn)
end

function OfficeSwitchEvent:run(connection)
    local placeable = self.placeable
    if placeable == nil or placeable.setOfficeSwitch == nil then
        return
    end
    if not connection:getIsServer() then
        g_server:broadcastEvent(OfficeSwitchEvent.new(placeable, self.isOn), false, connection, placeable)
    end
    placeable:setOfficeSwitch(self.isOn, true)
end

function OfficeSwitchEvent.send(placeable, isOn, noEventSend)
    if noEventSend then
        return
    end
    if g_server ~= nil then
        g_server:broadcastEvent(OfficeSwitchEvent.new(placeable, isOn), nil, nil, placeable)
    else
        g_client:getServerConnection():sendEvent(OfficeSwitchEvent.new(placeable, isOn))
    end
end
