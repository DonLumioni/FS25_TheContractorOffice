-- The tractor award: a prompt in front of it starts the engine. The sound is
-- the game's own, from one of its big green tractors: it starts, revs up twice
-- and stops. Pressing again stops it early. Only the player who pressed hears it.
PlaceableOfficeTractorSound = {}
-- The tractors to take the sound from, the first one found in the shop.
PlaceableOfficeTractorSound.TRACTORS = { "series8r", "series7r", "series9r", "series6r", "series6m", "series" }
PlaceableOfficeTractorSound.FOLDER = "data/vehicles/johndeere/"
-- The revs: at each time in seconds after the engine has started, from idle (0) to full (1).
PlaceableOfficeTractorSound.REVS = { { 0, 0 }, { 1.2, 0 }, { 2.1, 0.8 }, { 2.6, 0.85 }, { 3.8, 0.05 }, { 4.6, 0 }, { 5.6, 0.95 }, { 6.7, 1 }, { 8.2, 0.05 }, { 9.2, 0 } }
PlaceableOfficeTractorSound.IDLE_RPM = 850
PlaceableOfficeTractorSound.FULL_RPM = 2100
-- It is a model on a stand, so quieter than the real thing.
PlaceableOfficeTractorSound.VOLUME = 0.7

local TractorSoundActivatable = {}
local TractorSoundActivatable_mt = Class(TractorSoundActivatable)

function PlaceableOfficeTractorSound.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeTractorSound.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeTractorSound#triggerNode", "Where the player gets the prompt")
end

function PlaceableOfficeTractorSound.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "officeTractorSoundTriggerCallback", PlaceableOfficeTractorSound.officeTractorSoundTriggerCallback)
end

function PlaceableOfficeTractorSound.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeTractorSound)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeTractorSound)
end

function PlaceableOfficeTractorSound:onLoad(savegame)
    if not self.isClient then
        return
    end
    self.officeTractorSound = TractorSoundActivatable.new(self)
    self.officeTractorSoundTrigger = self.xmlFile:getValue("placeable.officeTractorSound#triggerNode", nil, self.components, self.i3dMappings)
    if self.officeTractorSoundTrigger ~= nil then
        addTrigger(self.officeTractorSoundTrigger, "officeTractorSoundTriggerCallback", self)
    end
end

function PlaceableOfficeTractorSound:onDelete()
    if self.officeTractorSound ~= nil then
        g_currentMission.activatableObjectsSystem:removeActivatable(self.officeTractorSound)
        self.officeTractorSound:delete()
        self.officeTractorSound = nil
    end
    if self.officeTractorSoundTrigger ~= nil then
        removeTrigger(self.officeTractorSoundTrigger)
        self.officeTractorSoundTrigger = nil
    end
end

function PlaceableOfficeTractorSound:officeTractorSoundTriggerCallback(triggerId, otherId, onEnter, onLeave, onStay)
    if (onEnter or onLeave) and g_localPlayer ~= nil and otherId == g_localPlayer.rootNode then
        if onEnter then
            g_currentMission.activatableObjectsSystem:addActivatable(self.officeTractorSound)
        else
            g_currentMission.activatableObjectsSystem:removeActivatable(self.officeTractorSound)
        end
    end
end

-- ---------- the engine ----------

-- The game's own green tractors in the shop, the best one first.
function PlaceableOfficeTractorSound.findTractors()
    local found, isFound = {}, {}
    for _, name in ipairs(PlaceableOfficeTractorSound.TRACTORS) do
        for _, item in ipairs(g_storeManager:getItems()) do
            local filename = string.lower(item.xmlFilename or "")
            if not isFound[filename] and string.find(filename, PlaceableOfficeTractorSound.FOLDER .. name, 1, true) ~= nil then
                isFound[filename] = true
                table.insert(found, item)
            end
        end
    end
    return found
end

-- The samples follow a real engine's revs. There is no engine here, so the
-- curves are taken off and worked out from our own revs instead.
local function detach(sample, node)
    sample.officeCurves = { volume = {}, pitch = {}, loopSynthesisRpm = {}, loopSynthesisLoad = {} }
    for attribute, curves in pairs(sample.officeCurves) do
        for name, index in pairs(SoundModifierType) do
            local curve = sample.modifiers[attribute] ~= nil and sample.modifiers[attribute][index] or nil
            if curve ~= nil then
                curves[name] = curve
            end
        end
    end
    sample.modifiers = {}
    for _, attribute in pairs(SoundManager.SAMPLE_MODIFIER_ATTRIBUTES) do
        sample.modifiers[attribute] = { hasModification = false }
    end
    sample.modifierTargetObject = nil
    sample.officeVolume = sample.volumeScale * PlaceableOfficeTractorSound.VOLUME
    sample.officePitch = sample.pitchScale
    sample.volumeScale = sample.officeVolume
    if sample.soundNode ~= nil and getParent(sample.soundNode) ~= node then
        link(node, sample.soundNode)
    end
end

-- The sounds of one tractor, or nil when it has no engine sound.
function PlaceableOfficeTractorSound.loadEngine(item, node)
    local xmlFile = XMLFile.loadIfExists("officeTractorSound", item.xmlFilename, Vehicle.xmlSchema)
    if xmlFile == nil then
        return nil
    end
    local baseDir = item.baseDir or ""
    local external = xmlFile:getValue("vehicle.base.sounds#filename")
    local target = { soundVolumeFactor = xmlFile:getValue("vehicle.base.sounds#volumeFactor") }
    if external ~= nil then
        target.externalSoundsFile = XMLFile.loadIfExists("officeTractorSounds", Utils.getFilename(external, baseDir), Vehicle.xmlSchemaSounds)
    end
    -- every sound comes from the model, whatever part of the tractor it names
    local components = { { node = node } }
    local mappings = setmetatable({}, { __index = function()
        return { nodeId = node, rootNode = node }
    end })
    local key = "vehicle.motorized.sounds"
    local engine = {
        start = g_soundManager:loadSampleFromXML(xmlFile, key, "motorStart", baseDir, components, 1, AudioGroup.VEHICLE, mappings, target),
        stop = g_soundManager:loadSampleFromXML(xmlFile, key, "motorStop", baseDir, components, 1, AudioGroup.VEHICLE, mappings, target),
        motor = g_soundManager:loadSamplesFromXML(xmlFile, key, "motor", baseDir, components, 0, AudioGroup.VEHICLE, mappings, target),
    }
    if target.externalSoundsFile ~= nil then
        target.externalSoundsFile:delete()
    end
    xmlFile:delete()
    engine.all = {}
    for _, sample in pairs({ engine.start or false, engine.stop or false, unpack(engine.motor) }) do
        if sample then
            table.insert(engine.all, sample)
            detach(sample, node)
        end
    end
    if #engine.motor == 0 then
        g_soundManager:deleteSamples(engine.all)
        return nil
    end
    return engine
end

function PlaceableOfficeTractorSound.getRevs(time)
    local revs = PlaceableOfficeTractorSound.REVS
    for i = 2, #revs do
        local from, to = revs[i - 1], revs[i]
        if time < to[1] then
            return from[2] + (to[2] - from[2]) * (time - from[1]) / (to[1] - from[1])
        end
    end
    return nil
end

-- Sets every engine sound for the revs, 0 to 1, and the load that goes with them.
function PlaceableOfficeTractorSound.setRevs(engine, revs, load)
    local values = {
        MOTOR_RPM = revs,
        MOTOR_RPM_REAL = PlaceableOfficeTractorSound.IDLE_RPM + revs * (PlaceableOfficeTractorSound.FULL_RPM - PlaceableOfficeTractorSound.IDLE_RPM),
        MOTOR_LOAD = load,
    }
    local function factor(curves)
        local result = 1
        for name, curve in pairs(curves) do
            result = result * curve:get(values[name] or 0)
        end
        return result
    end
    for _, sample in ipairs(engine.motor) do
        sample.volumeScale = sample.officeVolume * factor(sample.officeCurves.volume)
        sample.pitchScale = sample.officePitch * factor(sample.officeCurves.pitch)
        local curves = sample.officeCurves
        g_soundManager:setSampleLoopSynthesisParameters(sample,
            next(curves.loopSynthesisRpm) ~= nil and factor(curves.loopSynthesisRpm) or revs,
            next(curves.loopSynthesisLoad) ~= nil and factor(curves.loopSynthesisLoad) or load)
    end
end

-- ---------- the prompt ----------

function TractorSoundActivatable.new(placeable)
    local self = setmetatable({}, TractorSoundActivatable_mt)
    self.placeable = placeable
    self.activateText = "Start the tractor"
    self.isRunning = false
    return self
end

function TractorSoundActivatable:getIsActivatable()
    return not g_localPlayer:getIsInVehicle()
end

-- Loaded the first time someone starts it.
function TractorSoundActivatable:getEngine()
    if self.engine == nil and not self.hasFailed then
        self.node = createTransformGroup("officeTractorSound")
        link(self.placeable.rootNode, self.node)
        setTranslation(self.node, 0, 1, 0)
        for _, item in ipairs(PlaceableOfficeTractorSound.findTractors()) do
            local ok, engine = pcall(PlaceableOfficeTractorSound.loadEngine, item, self.node)
            if ok and engine ~= nil then
                self.engine = engine
                break
            elseif not ok then
                Logging.warning("TheContractorOffice: could not load the engine sound of %s: %s", item.xmlFilename, tostring(engine))
            end
        end
        self.hasFailed = self.engine == nil
    end
    return self.engine
end

function TractorSoundActivatable:run()
    if self.isRunning then
        self:stop(true)
        return
    end
    local engine = self:getEngine()
    if engine == nil then
        InfoDialog.show("Sorry, the tractor's engine sound could not be found.")
        return
    end
    self.isRunning = true
    self.activateText = "Stop the tractor"
    self.isTurning = false
    self.time = 0
    self.wait = 0
    if engine.start ~= nil then
        self.wait = math.min(math.max((engine.start.duration or 0) / 1000, 0.3), 5)
        g_soundManager:playSample(engine.start)
    end
    g_currentMission:addUpdateable(self)
end

function TractorSoundActivatable:update(dt)
    if not self.isRunning then
        return
    end
    self.time = self.time + dt / 1000
    local time = self.time - self.wait
    if time < 0 then
        return
    end
    local revs = PlaceableOfficeTractorSound.getRevs(time)
    if revs == nil then
        self:stop(true)
        return
    end
    local before = PlaceableOfficeTractorSound.getRevs(math.max(time - 0.1, 0)) or 0
    -- the engine works while the revs climb
    PlaceableOfficeTractorSound.setRevs(self.engine, revs, revs > before + 0.001 and 0.9 or revs * 0.3)
    if not self.isTurning then
        self.isTurning = true
        g_soundManager:playSamples(self.engine.motor)
    end
end

function TractorSoundActivatable:stop(withSound)
    if not self.isRunning then
        return
    end
    self.isRunning = false
    self.activateText = "Start the tractor"
    g_currentMission:removeUpdateable(self)
    g_soundManager:stopSample(self.engine.start)
    g_soundManager:stopSamples(self.engine.motor)
    if withSound and self.engine.stop ~= nil then
        g_soundManager:playSample(self.engine.stop)
    end
end

function TractorSoundActivatable:delete()
    self:stop(false)
    if self.engine ~= nil then
        g_soundManager:deleteSamples(self.engine.all)
        self.engine = nil
    end
    if self.node ~= nil and entityExists(self.node) then
        delete(self.node)
    end
    self.node = nil
end
