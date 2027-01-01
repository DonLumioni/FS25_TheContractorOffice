-- A burning fire: rows of pictures that take turns, for the flames and for the
-- smoke, a light that flickers with them, and the crackling. A fire that is seen
-- from all sides turns its pictures to the camera.
-- A fire with a prompt can be lit and put out. That is saved and sent to the
-- other players; everything else rests while nobody is near.
-- The log burner in the chill-out building also smokes from the building's pipe.
PlaceableOfficeFire = {}
PlaceableOfficeFire.FRAME_MS = 75       -- how long each picture of the flames shows
PlaceableOfficeFire.SMOKE_MS = 130
PlaceableOfficeFire.DISTANCE = 30       -- metres
PlaceableOfficeFire.FLUE_DISTANCE = 90
PlaceableOfficeFire.REACH = 2.2         -- from where it can be lit
-- where the building's pipe ends, in the building's own metres
PlaceableOfficeFire.FLUES = { ["/FS25_TheContractorsFurniture/xml/chillOut.xml"] = { 1.28, 5.81, -3.41 }, ["/FS25_TheContractorsYard/xml/chillOut.xml"] = { 1.28, 5.81, -3.41 } }

function PlaceableOfficeFire.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeFire.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeFire#flames", "Group with the pictures of the fire")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeFire#smoke", "Group with the pictures of the smoke")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeFire#flue", "Group with the smoke for the pipe of the building it stands in")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeFire#cold", "Shows only while the fire is out")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeFire#light", "The light it gives")
    schema:register(XMLValueType.BOOL, basePath .. ".officeFire#isOpen", "Seen from all sides: the pictures turn to the camera", false)
    schema:register(XMLValueType.BOOL, basePath .. ".officeFire#canSwitch", "The player can light it and put it out", false)
    SoundManager.registerSampleXMLPaths(schema, basePath .. ".officeFire.sounds", "crackle")
end

function PlaceableOfficeFire.registerSavegameXMLPaths(schema, basePath)
    schema:register(XMLValueType.BOOL, basePath .. "#isOut", "The fire is out", false)
    OfficeRename.registerOldPath(schema, XMLValueType.BOOL, basePath, "#isOut", "The fire is out, saved under the mod's old name")
end

function PlaceableOfficeFire.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "setOfficeSwitch", PlaceableOfficeFire.setOfficeSwitch)
end

function PlaceableOfficeFire.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onFinalizePlacement", "onUpdate", "onDelete", "onReadStream", "onWriteStream" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableOfficeFire)
    end
end

local function show(film, frame)
    setVisibility(getChildAt(film.group, film.frame), false)
    setVisibility(getChildAt(film.group, frame), true)
    film.frame = frame
end

local function newFilm(group, ms)
    local film = { group = group, frames = getNumOfChildren(group), frame = 0, wait = 0, ms = ms }
    for i = 0, film.frames - 1 do
        setVisibility(getChildAt(group, i), i == 0)
    end
    -- two fires next to each other don't burn alike
    show(film, math.random(0, film.frames - 1))
    return film
end

local function play(film, dt)
    film.wait = film.wait - dt
    if film.wait <= 0 then
        film.wait = film.ms
        show(film, (film.frame + 1) % film.frames)
        return true
    end
    return false
end

function PlaceableOfficeFire:onLoad(savegame)
    self.officeFireIsLit = true
    if not self.isClient then
        return
    end
    local function node(name)
        return self.xmlFile:getValue("placeable.officeFire#" .. name, nil, self.components, self.i3dMappings)
    end
    local fire = { films = {}, light = node("light"), cold = node("cold"), isOpen = self.xmlFile:getValue("placeable.officeFire#isOpen", false),
        canSwitch = self.xmlFile:getValue("placeable.officeFire#canSwitch", false), check = 0, isNear = true, level = 1, target = 1 }
    for _, name in ipairs({ "flames", "smoke" }) do
        local group = node(name)
        if group ~= nil then
            table.insert(fire.films, newFilm(group, name == "smoke" and PlaceableOfficeFire.SMOKE_MS or PlaceableOfficeFire.FRAME_MS))
        end
    end
    if #fire.films == 0 then
        return
    end
    local flue = node("flue")
    if flue ~= nil then
        fire.flue = newFilm(flue, PlaceableOfficeFire.SMOKE_MS)
        setVisibility(flue, false)
    end
    if fire.light ~= nil then
        fire.colour = { getLightColor(fire.light) }
    end
    if self.xmlFile:hasProperty("placeable.officeFire.sounds.crackle") then
        fire.sound = g_soundManager:loadSampleFromXML(self.xmlFile, "placeable.officeFire.sounds", "crackle", self.baseDirectory, self.components, 0, AudioGroup.ENVIRONMENT, self.i3dMappings, nil)
    end
    self.officeFire = fire
    PlaceableOfficeFire.showState(self)
end

function PlaceableOfficeFire:onFinalizePlacement()
    local fire = self.officeFire
    if fire ~= nil and fire.canSwitch and fire.switch == nil then
        fire.switch = OfficeSwitch.new(self, PlaceableOfficeFire.REACH, function()
            return self.officeFireIsLit and "Put the fire out" or "Light the fire"
        end, function()
            self:setOfficeSwitch(not self.officeFireIsLit)
        end)
    end
end

function PlaceableOfficeFire:onDelete()
    local fire = self.officeFire
    if fire == nil then
        return
    end
    self.officeFire = nil
    if fire.switch ~= nil then
        fire.switch:delete()
    end
    if fire.sound ~= nil then
        g_soundManager:deleteSample(fire.sound)
    end
end

-- ---------- lit or out ----------

function PlaceableOfficeFire:setOfficeSwitch(isLit, noEventSend)
    if isLit == self.officeFireIsLit then
        return
    end
    self.officeFireIsLit = isLit
    OfficeSwitchEvent.send(self, isLit, noEventSend)
    PlaceableOfficeFire.showState(self)
end

function PlaceableOfficeFire.showState(placeable)
    local fire, isLit = placeable.officeFire, placeable.officeFireIsLit
    if fire == nil then
        return
    end
    for _, film in ipairs(fire.films) do
        setVisibility(film.group, isLit)
    end
    if fire.light ~= nil then
        setVisibility(fire.light, isLit)
        fire.level = 0.3
    end
    if fire.cold ~= nil then
        setVisibility(fire.cold, not isLit)
    end
    fire.check = 0
end

function PlaceableOfficeFire:saveToXMLFile(xmlFile, key, usedModNames)
    if not self.officeFireIsLit then
        xmlFile:setValue(key .. "#isOut", true)
    end
end

function PlaceableOfficeFire:loadFromXMLFile(xmlFile, key)
    key = OfficeRename.getSavedKey(xmlFile, key)
    self.officeFireIsLit = not xmlFile:getValue(key .. "#isOut", false)
    PlaceableOfficeFire.showState(self)
end

function PlaceableOfficeFire:onWriteStream(streamId, connection)
    streamWriteBool(streamId, self.officeFireIsLit)
end

function PlaceableOfficeFire:onReadStream(streamId, connection)
    self.officeFireIsLit = streamReadBool(streamId)
    PlaceableOfficeFire.showState(self)
end

-- ---------- burning ----------

-- Turns a picture about its upright axis to a point in the world.
local function face(group, cx, cy, cz)
    local x, _, z = worldToLocal(getParent(group), cx, cy, cz)
    local gx, _, gz = getTranslation(group)
    x, z = x - gx, z - gz
    if x * x + z * z > 0.0001 then
        setRotation(group, 0, math.atan2(x, z), 0)
    end
end

-- The end of the pipe over this fire, if it stands in one of our buildings.
local function findFlue(placeable)
    local x, _, z = getWorldTranslation(placeable.rootNode)
    for _, building in ipairs(g_currentMission.placeableSystem.placeables) do
        for name, flue in pairs(PlaceableOfficeFire.FLUES) do
            local file = building.configFileName
            if type(file) == "string" and building.rootNode ~= nil and string.sub(file, -#name) == name then
                local fx, fy, fz = localToWorld(building.rootNode, flue[1], flue[2], flue[3])
                if (fx - x) ^ 2 + (fz - z) ^ 2 < 0.36 then
                    return fx, fy, fz
                end
            end
        end
    end
    return nil
end

local function updateFlue(placeable, fire)
    local isShown = false
    if placeable.officeFireIsLit and fire.distance < PlaceableOfficeFire.FLUE_DISTANCE then
        local x, y, z = findFlue(placeable)
        if x ~= nil then
            isShown = true
            setWorldTranslation(fire.flue.group, x, y, z)
        end
    end
    fire.flue.isShown = isShown
    setVisibility(fire.flue.group, isShown)
end

function PlaceableOfficeFire:onUpdate(dt)
    local fire = self.officeFire
    if fire == nil then
        return
    end
    self:raiseActive()
    local camera = g_cameraManager ~= nil and g_cameraManager:getActiveCamera() or nil
    local hasCamera = camera ~= nil and camera ~= 0
    fire.check = fire.check - dt
    if fire.check <= 0 then
        fire.check = 1000
        if hasCamera then
            local x, y, z = getWorldTranslation(fire.films[1].group)
            local cx, cy, cz = getWorldTranslation(camera)
            fire.distance = math.sqrt((x - cx) ^ 2 + (y - cy) ^ 2 + (z - cz) ^ 2)
            fire.isNear = fire.distance < PlaceableOfficeFire.DISTANCE
            if fire.flue ~= nil then
                updateFlue(self, fire)
            end
        end
        if fire.sound ~= nil then
            local isWanted = self.officeFireIsLit and fire.isNear and hasCamera
            if isWanted ~= g_soundManager:getIsSamplePlaying(fire.sound) then
                if isWanted then
                    g_soundManager:playSample(fire.sound)
                else
                    g_soundManager:stopSample(fire.sound)
                end
            end
        end
    end
    if not self.officeFireIsLit then
        return
    end
    if fire.flue ~= nil and fire.flue.isShown and hasCamera then
        face(fire.flue.group, getWorldTranslation(camera))
        play(fire.flue, dt)
    end
    -- from further away it stands still, but it still turns
    if fire.isOpen and hasCamera then
        local cx, cy, cz = getWorldTranslation(camera)
        for _, film in ipairs(fire.films) do
            face(film.group, cx, cy, cz)
        end
    end
    if not fire.isNear then
        return
    end
    for i, film in ipairs(fire.films) do
        if play(film, dt) and i == 1 then
            fire.target = 0.82 + 0.36 * math.random()
        end
    end
    if fire.light ~= nil then
        fire.level = fire.level + (fire.target - fire.level) * math.min(dt / 120, 1)
        local r, g, b = fire.colour[1], fire.colour[2], fire.colour[3]
        setLightColor(fire.light, r * fire.level, g * fire.level, b * fire.level)
    end
end
