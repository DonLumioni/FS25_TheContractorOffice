-- The radio: prompts next to it switch the game's own radio on and off and change
-- the channel, with whatever stations the player has. The game's setting decides
-- how it sounds: with the radio "in vehicles only" this one plays in the room and
-- fades as the player walks away; with "always" it switches the radio everywhere.
-- Each player hears and switches it for themselves.
-- A jukebox is a radio whose tubes shine while it is on.
PlaceableOfficeRadio = {}
PlaceableOfficeRadio.REACH = 1.7   -- m, from where it can be switched
PlaceableOfficeRadio.NEAR = 3      -- m, full volume up to here
PlaceableOfficeRadio.FAR = 16      -- m, silent from here
PlaceableOfficeRadio.TUBES_MS = 240 -- how long each picture of a jukebox's tubes shows
-- The radio that is on, of all those placed. There is only one programme.
PlaceableOfficeRadio.playing = nil

local OfficeRadio = {}
local OfficeRadio_mt = Class(OfficeRadio)

function PlaceableOfficeRadio.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeRadio.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeRadio"
    schema:register(XMLValueType.STRING, key .. "#name", "What the prompts call it", "radio")
    schema:register(XMLValueType.NODE_INDEX, key .. "#lit", "Group with pictures that take turns while it is on")
    schema:register(XMLValueType.NODE_INDEX, key .. "#unlit", "Shows while it is off")
    schema:register(XMLValueType.NODE_INDEX, key .. "#light", "The light it gives while it is on")
end

function PlaceableOfficeRadio.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeRadio)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeRadio)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeRadio)
end

function PlaceableOfficeRadio:onLoad(savegame)
    if not self.isClient then
        return
    end
    local function value(name, default)
        return self.xmlFile:getValue("placeable.officeRadio#" .. name, default, self.components, self.i3dMappings)
    end
    self.officeRadioParts = { name = self.xmlFile:getValue("placeable.officeRadio#name", "radio"), lit = value("lit"), unlit = value("unlit"), light = value("light") }
end

function PlaceableOfficeRadio:onFinalizePlacement()
    if self.isClient and self.officeRadio == nil then
        self.officeRadio = OfficeRadio.new(self)
        g_currentMission:addUpdateable(self.officeRadio.watcher)
    end
end

function PlaceableOfficeRadio:onDelete()
    local radio = self.officeRadio
    if radio ~= nil then
        self.officeRadio = nil
        g_currentMission:removeUpdateable(radio.watcher)
        g_currentMission.activatableObjectsSystem:removeActivatable(radio)
        if PlaceableOfficeRadio.playing == radio then
            radio:switchOff()
        end
    end
end

-- ---------- the game's radio ----------

local function getIsVehicleOnly()
    return g_gameSettings:getValue(GameSettings.SETTING.RADIO_VEHICLE_ONLY) == true
end

local function getIsPlaying()
    return g_soundPlayer ~= nil and g_soundPlayer:getIsPlaying() == true
end

-- How loud the radio is next to the player's own radio volume, 0 to 1.
local function setLoudness(loudness)
    g_soundMixer:setAudioGroupVolumeFactor(AudioGroup.RADIO, g_gameSettings:getValue(GameSettings.SETTING.VOLUME_RADIO) * loudness)
end

-- ---------- one radio ----------

function OfficeRadio.new(placeable)
    local self = setmetatable({}, OfficeRadio_mt)
    self.placeable = placeable
    self.parts = placeable.officeRadioParts or {}
    self.name = self.parts.name or "radio"
    self.activateText = "Turn the " .. self.name .. " on"
    self.frame, self.frameMs = 0, 0
    self:setShines(false)
    self.isNear = false
    -- apart from the prompt, whose own update the game only calls while it shows
    self.watcher = { update = function(_, dt)
        self:watch(dt)
    end }
    return self
end

-- From the player to the radio in metres, nil when there is no player on foot.
function OfficeRadio:getPlayerDistance()
    local player = g_localPlayer
    if player == nil or player:getIsInVehicle() or self.placeable.rootNode == nil then
        return nil
    end
    local px, py, pz = getWorldTranslation(player.rootNode)
    local x, y, z = getWorldTranslation(self.placeable.rootNode)
    if math.abs(py - y) > 3 then
        return math.huge
    end
    return MathUtil.vector2Length(px - x, pz - z)
end

function OfficeRadio:getIsOn()
    if getIsVehicleOnly() then
        return PlaceableOfficeRadio.playing == self
    end
    return getIsPlaying()
end

function OfficeRadio:setShines(shines)
    self.shines = shines
    for name, isShown in pairs({ lit = shines, unlit = not shines, light = shines }) do
        if self.parts[name] ~= nil then
            setVisibility(self.parts[name], isShown)
        end
    end
    if self.parts.lit ~= nil then
        for i = 0, getNumOfChildren(self.parts.lit) - 1 do
            setVisibility(getChildAt(self.parts.lit, i), i == self.frame)
        end
    end
end

-- The tubes of a jukebox: colours that travel while it plays.
function OfficeRadio:shine(dt)
    if self.parts.lit == nil then
        return
    end
    local isOn = self:getIsOn()
    if isOn ~= self.shines then
        self:setShines(isOn)
    end
    self.frameMs = self.frameMs + dt
    if isOn and self.frameMs >= PlaceableOfficeRadio.TUBES_MS then
        self.frameMs = 0
        setVisibility(getChildAt(self.parts.lit, self.frame), false)
        self.frame = (self.frame + 1) % getNumOfChildren(self.parts.lit)
        setVisibility(getChildAt(self.parts.lit, self.frame), true)
    end
end

function OfficeRadio:watch(dt)
    OfficeSwitch.turnMarkers(self.placeable)
    self:shine(dt)
    local distance = self:getPlayerDistance()
    local isNear = distance ~= nil and distance < PlaceableOfficeRadio.REACH
    if isNear ~= self.isNear then
        self.isNear = isNear
        if isNear then
            g_currentMission.activatableObjectsSystem:addActivatable(self)
        else
            g_currentMission.activatableObjectsSystem:removeActivatable(self)
        end
    end
    if PlaceableOfficeRadio.playing == self then
        self:follow(distance)
    end
end

-- While it is on: louder and softer with the distance, and out of the way of the
-- radio in a vehicle.
function OfficeRadio:follow(distance)
    if not getIsVehicleOnly() then
        -- the player has set the radio to play everywhere: the game looks after it
        PlaceableOfficeRadio.playing = nil
        setLoudness(1)
        return
    end
    if distance == nil then
        if not self.isAway then
            self.isAway = true
            setLoudness(1)
            local vehicle = g_localPlayer ~= nil and g_localPlayer.getCurrentVehicle ~= nil and g_localPlayer:getCurrentVehicle() or nil
            if g_gameSettings:getValue(GameSettings.SETTING.RADIO_IS_ACTIVE) ~= true or vehicle == nil or not vehicle.supportsRadio then
                g_soundPlayer:pause()
            end
        end
        return
    end
    self.isAway = false
    local loudness = math.min(math.max((PlaceableOfficeRadio.FAR - distance) / (PlaceableOfficeRadio.FAR - PlaceableOfficeRadio.NEAR), 0), 1)
    if loudness > 0 then
        setLoudness(loudness * loudness)
        if not getIsPlaying() then
            g_soundPlayer:play()
        end
    elseif getIsPlaying() then
        g_soundPlayer:pause()
    end
end

function OfficeRadio:switchOn()
    if not getIsVehicleOnly() then
        -- the game starts and stops its radio when this setting changes
        g_gameSettings:setValue(GameSettings.SETTING.RADIO_IS_ACTIVE, true)
        if not getIsPlaying() then
            g_currentMission:playRadio()
        end
        return
    end
    PlaceableOfficeRadio.playing = self
    self.isAway = false
    g_soundPlayer:play()
end

function OfficeRadio:switchOff()
    if not getIsVehicleOnly() then
        g_gameSettings:setValue(GameSettings.SETTING.RADIO_IS_ACTIVE, false)
        if getIsPlaying() then
            g_currentMission:pauseRadio()
        end
        return
    end
    local wasAway = self.isAway
    PlaceableOfficeRadio.playing = nil
    setLoudness(1)
    if not wasAway then
        g_soundPlayer:pause()
    end
end

-- ---------- the prompts ----------

function OfficeRadio:getIsActivatable()
    return not g_localPlayer:getIsInVehicle()
end

function OfficeRadio:getDistance(x, y, z)
    return self:getPlayerDistance() or math.huge
end

function OfficeRadio:registerCustomInput(inputContext)
    if inputContext ~= PlayerInputComponent.INPUT_CONTEXT_NAME then
        return
    end
    local function add(action, callback)
        if action == nil then
            return nil
        end
        local _, eventId = g_inputBinding:registerActionEvent(action, self, callback, false, true, false, true)
        if eventId ~= nil then
            g_inputBinding:setActionEventTextPriority(eventId, GS_PRIO_VERY_HIGH)
        end
        return eventId
    end
    self.toggleEventId = add(InputAction.ACTIVATE_OBJECT, OfficeRadio.onToggle)
    self.nextEventId = add(InputAction.OFFICE_RADIO_NEXT, OfficeRadio.onNext)
    self.previousEventId = add(InputAction.OFFICE_RADIO_PREVIOUS, OfficeRadio.onPrevious)
    self:updateTexts()
end

function OfficeRadio:removeCustomInput(inputContext)
    g_inputBinding:removeActionEventsByTarget(self)
    self.toggleEventId, self.nextEventId, self.previousEventId = nil, nil, nil
end

function OfficeRadio:updateTexts()
    local isOn = self:getIsOn()
    self.activateText = "Turn the " .. self.name .. (isOn and " off" or " on")
    if self.toggleEventId ~= nil then
        g_inputBinding:setActionEventText(self.toggleEventId, self.activateText)
        g_inputBinding:setActionEventTextVisibility(self.toggleEventId, true)
    end
    for eventId, text in pairs({ [self.nextEventId or 0] = "Next channel", [self.previousEventId or -1] = "Previous channel" }) do
        if eventId == self.nextEventId or eventId == self.previousEventId then
            g_inputBinding:setActionEventText(eventId, text)
            g_inputBinding:setActionEventTextVisibility(eventId, isOn)
            g_inputBinding:setActionEventActive(eventId, isOn)
        end
    end
end

function OfficeRadio:update(dt)
    self:updateTexts()
end

function OfficeRadio:run()
    if g_soundPlayer == nil then
        InfoDialog.show("Sorry, the game's radio is not available here.")
        return
    end
    if self:getIsOn() then
        self:switchOff()
    else
        self:switchOn()
    end
    self:updateTexts()
end

function OfficeRadio:onToggle()
    self:run()
end

-- The game shows the name of the new channel by itself.
function OfficeRadio:onNext()
    if g_soundPlayer ~= nil and self:getIsOn() then
        g_soundPlayer:nextChannel()
    end
end

function OfficeRadio:onPrevious()
    if g_soundPlayer ~= nil and self:getIsOn() then
        g_soundPlayer:previousChannel()
    end
end
