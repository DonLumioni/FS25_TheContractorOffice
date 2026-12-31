-- The coffee cabinet at work: the prompt starts a round of drinks. The kettle
-- boils, the machine pours a cup and both steam for a while. Everyone near sees
-- it, and nothing is saved.
PlaceableOfficeBrew = {}
PlaceableOfficeBrew.REACH = 1.7
PlaceableOfficeBrew.FRAME_MS = 110
PlaceableOfficeBrew.LENGTH = 42        -- seconds until the last steam is gone
PlaceableOfficeBrew.POUR = { 4.0, 12.0 }  -- the machine runs, with its lamp on
-- when each steam starts, is at its fullest, starts to fade and is gone
PlaceableOfficeBrew.STEAM = { kettle = { 2.0, 8.0, 11.5, 17.0 }, cup = { 6.0, 12.0, 28.0, 42.0 } }

function PlaceableOfficeBrew.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeBrew.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeBrew"
    schema:register(XMLValueType.NODE_INDEX, key .. "#pour", "Shows while the coffee runs")
    schema:register(XMLValueType.NODE_INDEX, key .. "#kettle", "Group with the pictures of the steam from the kettle")
    schema:register(XMLValueType.NODE_INDEX, key .. "#cup", "Group with the pictures of the steam over the cup")
    SoundManager.registerSampleXMLPaths(schema, key .. ".sounds", "brew")
end

function PlaceableOfficeBrew.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "setOfficeSwitch", PlaceableOfficeBrew.setOfficeSwitch)
end

function PlaceableOfficeBrew.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onFinalizePlacement", "onUpdate", "onDelete" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableOfficeBrew)
    end
end

function PlaceableOfficeBrew:onLoad(savegame)
    if not self.isClient then
        return
    end
    local function node(name)
        return self.xmlFile:getValue("placeable.officeBrew#" .. name, nil, self.components, self.i3dMappings)
    end
    local brew = { pour = node("pour"), films = {} }
    if brew.pour ~= nil then
        setVisibility(brew.pour, false)
    end
    for name, times in pairs(PlaceableOfficeBrew.STEAM) do
        local group = node(name)
        if group ~= nil then
            setVisibility(group, false)
            local film = { group = group, times = times, frames = getNumOfChildren(group), frame = 0, wait = 0 }
            for i = 0, film.frames - 1 do
                setVisibility(getChildAt(group, i), i == 0)
            end
            table.insert(brew.films, film)
        end
    end
    if self.xmlFile:hasProperty("placeable.officeBrew.sounds.brew") then
        brew.sound = g_soundManager:loadSampleFromXML(self.xmlFile, "placeable.officeBrew.sounds", "brew", self.baseDirectory, self.components, 1, AudioGroup.ENVIRONMENT, self.i3dMappings, nil)
    end
    self.officeBrew = brew
end

function PlaceableOfficeBrew:onFinalizePlacement()
    local brew = self.officeBrew
    if brew ~= nil and brew.switch == nil then
        brew.switch = OfficeSwitch.new(self, PlaceableOfficeBrew.REACH, function()
            return brew.seconds == nil and "Make a brew" or nil
        end, function()
            self:setOfficeSwitch(true)
        end)
    end
end

function PlaceableOfficeBrew:onDelete()
    local brew = self.officeBrew
    if brew == nil then
        return
    end
    self.officeBrew = nil
    if brew.switch ~= nil then
        brew.switch:delete()
    end
    if brew.sound ~= nil then
        g_soundManager:deleteSample(brew.sound)
    end
end

function PlaceableOfficeBrew:setOfficeSwitch(isOn, noEventSend)
    OfficeSwitchEvent.send(self, isOn, noEventSend)
    local brew = self.officeBrew
    if brew == nil or brew.seconds ~= nil then
        return
    end
    brew.seconds = 0
    if brew.sound ~= nil then
        g_soundManager:playSample(brew.sound)
    end
    self:raiseActive()
end

-- How much steam there is, 0 to 1.
function PlaceableOfficeBrew.getSteam(times, seconds)
    if seconds <= times[1] or seconds >= times[4] then
        return 0
    elseif seconds < times[2] then
        return (seconds - times[1]) / (times[2] - times[1])
    elseif seconds > times[3] then
        return (times[4] - seconds) / (times[4] - times[3])
    end
    return 1
end

function PlaceableOfficeBrew:onUpdate(dt)
    local brew = self.officeBrew
    if brew == nil or brew.seconds == nil then
        return
    end
    self:raiseActive()
    brew.seconds = brew.seconds + dt / 1000
    if brew.pour ~= nil then
        setVisibility(brew.pour, brew.seconds > PlaceableOfficeBrew.POUR[1] and brew.seconds < PlaceableOfficeBrew.POUR[2])
    end
    local camera = g_cameraManager ~= nil and g_cameraManager:getActiveCamera() or nil
    for _, film in ipairs(brew.films) do
        local steam = PlaceableOfficeBrew.getSteam(film.times, brew.seconds)
        setVisibility(film.group, steam > 0.05)
        if steam > 0.05 then
            setScale(film.group, 0.5 + 0.5 * steam, steam, 0.5 + 0.5 * steam)
            film.wait = film.wait - dt
            if film.wait <= 0 then
                film.wait = PlaceableOfficeBrew.FRAME_MS
                setVisibility(getChildAt(film.group, film.frame), false)
                film.frame = (film.frame + 1) % film.frames
                setVisibility(getChildAt(film.group, film.frame), true)
            end
            if camera ~= nil and camera ~= 0 then
                local x, _, z = worldToLocal(getParent(film.group), getWorldTranslation(camera))
                local gx, _, gz = getTranslation(film.group)
                if (x - gx) ^ 2 + (z - gz) ^ 2 > 0.0001 then
                    setRotation(film.group, 0, math.atan2(x - gx, z - gz), 0)
                end
            end
        end
    end
    if brew.seconds >= PlaceableOfficeBrew.LENGTH then
        brew.seconds = nil
    end
end
