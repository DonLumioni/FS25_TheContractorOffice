-- A television with channels. Whoever stands in front of it changes the channel,
-- for everybody on the server. A channel is a row of pictures that take turns by
-- themselves; after the last channel the television goes off.
-- The channel marked isOwn shows the player's own pictures, from the folder tv
-- in the mod's settings folder. They are read on each player's own computer, so
-- in multiplayer everybody sees their own; without any it shows how to add them.
PlaceableOfficeTv = {}
PlaceableOfficeTv.REACH = 2.4        -- m, from where the channel can be changed
PlaceableOfficeTv.DISTANCE = 40      -- m, further away the pictures stand still
PlaceableOfficeTv.SECONDS = 10       -- how long each picture shows
PlaceableOfficeTv.MAX_OWN = 60       -- pictures of the player's own
PlaceableOfficeTv.SETTINGS = g_currentModSettingsDirectory
PlaceableOfficeTv.FOLDER = "tv/"
PlaceableOfficeTv.EXTENSIONS = { dds = true, png = true }
-- A flat square with the picture the right way up for players' own files (the
-- mod's own pictures are stored upside down): "logoTurned" in this file.
PlaceableOfficeTv.OVERLAY = "i3d/officeOverlay.i3d"
PlaceableOfficeTv.OVERLAY_SHAPE = 2
PlaceableOfficeTv.README = [==[
THE CONTRACTORS FURNITURE - YOUR OWN PICTURES ON THE TELEVISIONS

Put your pictures in this folder as .png or .dds files, with any names.
Screenshots from the game are .png files already. Pictures from a phone or a
camera are often .jpg: open them in Paint and save them as PNG first.

- Wide pictures fit best, 16:9, for example 1280 x 720 or 1920 x 1080.
- They show in order of their names, 10 seconds each, up to 60 pictures.
- In the game, stand in front of a television and change the channel to
  "Your own pictures". New files show the next time you change to it.
- In multiplayer you see your pictures, and the others see their own.
]==]

function PlaceableOfficeTv.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeTv.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeTv"
    schema:register(XMLValueType.NODE_INDEX, key .. "#node", "Shape with the picture")
    schema:register(XMLValueType.STRING, key .. "#ownTranslation", "Middle of the screen for the player's own pictures, x y z in metres")
    schema:register(XMLValueType.STRING, key .. "#ownSize", "Its width and height in metres")
    schema:register(XMLValueType.BOOL, key .. ".channel(?)#isOwn", "Shows the player's own pictures, or its picture without any", false)
    schema:register(XMLValueType.STRING, key .. ".channel(?)#name", "What the prompt calls it")
    schema:register(XMLValueType.BOOL, key .. ".channel(?)#hasForecast", "The live forecast shows over this channel", false)
    schema:register(XMLValueType.STRING, key .. ".channel(?).picture(?)#filename", "Picture in the mod")
end

function PlaceableOfficeTv.registerSavegameXMLPaths(schema, basePath)
    schema:register(XMLValueType.INT, basePath .. "#channel", "The channel it is on, 0 for off", 1)
    OfficeRename.registerOldPath(schema, XMLValueType.INT, basePath, "#channel", "The channel, saved under the mod's old name")
end

function PlaceableOfficeTv.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "setOfficeSwitch", PlaceableOfficeTv.setOfficeSwitch)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeTv", PlaceableOfficeTv.updateOfficeTv)
end

function PlaceableOfficeTv.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onFinalizePlacement", "onDelete", "onReadStream", "onWriteStream" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableOfficeTv)
    end
end

-- Makes the folder for the player's own pictures, once per game.
function PlaceableOfficeTv.createFolder()
    local settings = PlaceableOfficeTv.SETTINGS
    if PlaceableOfficeTv.hasFolder or settings == nil then
        return
    end
    PlaceableOfficeTv.hasFolder = true
    createFolder(settings)
    createFolder(settings .. PlaceableOfficeTv.FOLDER)
    local file = createFile(settings .. PlaceableOfficeTv.FOLDER .. "README.txt", FileAccess.WRITE)
    if file ~= nil and file ~= 0 then
        fileWrite(file, (PlaceableOfficeTv.README:gsub("\r?\n", "\r\n")))
        delete(file)
    end
end

-- The player's own pictures, in order of their names.
function PlaceableOfficeTv.getOwnPictures()
    local pictures = {}
    if PlaceableOfficeTv.SETTINGS == nil then
        return pictures
    end
    local folder = PlaceableOfficeTv.SETTINGS .. PlaceableOfficeTv.FOLDER
    local listener = { onFile = function(_, filename, isDirectory)
        local extension = string.match(filename, "%.(%a+)$")
        if not isDirectory and extension ~= nil and PlaceableOfficeTv.EXTENSIONS[string.lower(extension)] then
            table.insert(pictures, folder .. filename)
        end
    end }
    getFiles((string.gsub(folder, "/$", "")), "onFile", listener)
    table.sort(pictures, function(a, b)
        return string.lower(a) < string.lower(b)
    end)
    while #pictures > PlaceableOfficeTv.MAX_OWN do
        table.remove(pictures)
    end
    return pictures
end

local function numbers(text)
    local values = {}
    for value in string.gmatch(text or "", "%S+") do
        table.insert(values, tonumber(value))
    end
    return values
end

-- The screen for the player's own pictures, in front of the television's own.
local function loadOwnScreen(self, tv)
    local at = numbers(self.xmlFile:getValue("placeable.officeTv#ownTranslation"))
    local size = numbers(self.xmlFile:getValue("placeable.officeTv#ownSize"))
    if tv.node == nil or #at ~= 3 or #size ~= 2 then
        return
    end
    local filename = Utils.getFilename(PlaceableOfficeTv.OVERLAY, self.baseDirectory)
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(filename, false, false)
    if overlay == nil or overlay == 0 then
        return
    end
    tv.requestId = requestId
    tv.ownNode = clone(getChildAt(getChildAt(overlay, 0), PlaceableOfficeTv.OVERLAY_SHAPE), false, false, false)
    link(getParent(tv.node), tv.ownNode)
    setTranslation(tv.ownNode, at[1], at[2], at[3])
    setScale(tv.ownNode, size[1], size[2], 1)
    setVisibility(tv.ownNode, false)
    delete(overlay)
end

function PlaceableOfficeTv:onLoad(savegame)
    -- the server needs the number of channels too, also one without a screen
    local tv = { channels = {}, channel = 1 }
    self.xmlFile:iterate("placeable.officeTv.channel", function(_, key)
        local channel = { name = self.xmlFile:getValue(key .. "#name", "the next one"), hasForecast = self.xmlFile:getValue(key .. "#hasForecast", false), isOwn = self.xmlFile:getValue(key .. "#isOwn", false), pictures = {} }
        self.xmlFile:iterate(key .. ".picture", function(_, pictureKey)
            -- getFilename gives two values, and table.insert would take both
            local filename = Utils.getFilename(self.xmlFile:getValue(pictureKey .. "#filename"), self.baseDirectory)
            table.insert(channel.pictures, filename)
        end)
        if #channel.pictures > 0 then
            table.insert(tv.channels, channel)
        end
    end)
    if #tv.channels == 0 then
        return
    end
    if self.isClient then
        tv.node = self.xmlFile:getValue("placeable.officeTv#node", nil, self.components, self.i3dMappings)
        loadOwnScreen(self, tv)
        local ok, message = pcall(PlaceableOfficeTv.createFolder)
        if not ok then
            Logging.warning("TheContractorOffice: could not make the folder for your own TV pictures: %s", tostring(message))
        end
    end
    self.officeTv = tv
end

function PlaceableOfficeTv:onFinalizePlacement()
    local tv = self.officeTv
    if tv == nil or not self.isClient or tv.switch ~= nil then
        return
    end
    tv.switch = OfficeSwitch.new(self, PlaceableOfficeTv.REACH, function()
        local nextChannel = tv.channels[tv.channel + 1]
        if tv.channel == 0 then
            return "Turn the TV on: " .. tv.channels[1].name
        elseif nextChannel ~= nil then
            return "Change channel: " .. nextChannel.name
        end
        return "Turn the TV off"
    end, function()
        self:setOfficeSwitch(true)
    end)
    tv.switch.onWatch = function()
        self:updateOfficeTv(false)
    end
    self:updateOfficeTv(true)
end

function PlaceableOfficeTv:onDelete()
    local tv = self.officeTv
    self.officeTv = nil
    if tv ~= nil and tv.switch ~= nil then
        tv.switch:delete()
    end
    if tv ~= nil and tv.requestId ~= nil then
        g_i3DManager:releaseSharedI3DFile(tv.requestId)
    end
end

function PlaceableOfficeTv:saveToXMLFile(xmlFile, key, usedModNames)
    if self.officeTv ~= nil then
        xmlFile:setValue(key .. "#channel", self.officeTv.channel)
    end
end

function PlaceableOfficeTv:loadFromXMLFile(xmlFile, key)
    key = OfficeRename.getSavedKey(xmlFile, key)
    local tv = self.officeTv
    if tv ~= nil then
        tv.channel = math.max(0, math.min(#tv.channels, xmlFile:getValue(key .. "#channel", 1)))
        self:updateOfficeTv(true)
    end
end

function PlaceableOfficeTv:onWriteStream(streamId, connection)
    streamWriteUInt8(streamId, self.officeTv ~= nil and self.officeTv.channel or 0)
end

function PlaceableOfficeTv:onReadStream(streamId, connection)
    local channel = streamReadUInt8(streamId)
    if self.officeTv ~= nil then
        self.officeTv.channel = math.min(#self.officeTv.channels, channel)
        self:updateOfficeTv(true)
    end
end

-- One press: the next channel, then off, then the first again.
function PlaceableOfficeTv:setOfficeSwitch(isOn, noEventSend)
    OfficeSwitchEvent.send(self, isOn, noEventSend)
    local tv = self.officeTv
    if tv ~= nil then
        tv.channel = (tv.channel + 1) % (#tv.channels + 1)
        tv.sinceMs = g_time
        self:updateOfficeTv(true)
    end
end

-- Shows the picture whose turn it is; now: also from far away.
function PlaceableOfficeTv:updateOfficeTv(now)
    local tv = self.officeTv
    if tv == nil or tv.node == nil then
        return
    end
    local forecast = self.officeWeather ~= nil and self.officeWeather.root or nil
    local channel = tv.channels[tv.channel]
    if now then
        -- the folder is read again at every change to the channel
        tv.own = nil
        if channel ~= nil and channel.isOwn and tv.ownNode ~= nil then
            local ok, pictures = pcall(PlaceableOfficeTv.getOwnPictures)
            if ok and #pictures > 0 then
                tv.own = pictures
            end
        end
        setVisibility(tv.node, channel ~= nil and tv.own == nil)
        if tv.ownNode ~= nil then
            setVisibility(tv.ownNode, tv.own ~= nil)
        end
        if forecast ~= nil then
            setVisibility(forecast, channel ~= nil and channel.hasForecast)
        end
    end
    if channel == nil then
        return
    end
    local pictures, node = tv.own or channel.pictures, tv.own ~= nil and tv.ownNode or tv.node
    local index = math.floor((g_time - (tv.sinceMs or 0)) / (PlaceableOfficeTv.SECONDS * 1000)) % #pictures + 1
    local filename = pictures[index]
    if filename == tv.shown or not (now or tv.switch:getPlayerDistance() < PlaceableOfficeTv.DISTANCE) then
        return
    end
    tv.shown = filename
    setMaterial(node, setMaterialDiffuseMapFromFile(getMaterial(tv.node, 0), filename, true, true, false), 0)
end
