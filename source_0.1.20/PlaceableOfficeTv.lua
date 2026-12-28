-- A television with channels. Whoever stands in front of it changes the channel,
-- for everybody on the server. A channel is a row of pictures that take turns by
-- themselves; after the last channel the television goes off.
PlaceableOfficeTv = {}
PlaceableOfficeTv.REACH = 2.4        -- m, from where the channel can be changed
PlaceableOfficeTv.DISTANCE = 40      -- m, further away the pictures stand still
PlaceableOfficeTv.SECONDS = 10       -- how long each picture shows

function PlaceableOfficeTv.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeTv.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeTv"
    schema:register(XMLValueType.NODE_INDEX, key .. "#node", "Shape with the picture")
    schema:register(XMLValueType.STRING, key .. ".channel(?)#name", "What the prompt calls it")
    schema:register(XMLValueType.BOOL, key .. ".channel(?)#hasForecast", "The live forecast shows over this channel", false)
    schema:register(XMLValueType.STRING, key .. ".channel(?).picture(?)#filename", "Picture in the mod")
end

function PlaceableOfficeTv.registerSavegameXMLPaths(schema, basePath)
    schema:register(XMLValueType.INT, basePath .. "#channel", "The channel it is on, 0 for off", 1)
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

function PlaceableOfficeTv:onLoad(savegame)
    -- the server needs the number of channels too, also one without a screen
    local tv = { channels = {}, channel = 1 }
    self.xmlFile:iterate("placeable.officeTv.channel", function(_, key)
        local channel = { name = self.xmlFile:getValue(key .. "#name", "the next one"), hasForecast = self.xmlFile:getValue(key .. "#hasForecast", false), pictures = {} }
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
end

function PlaceableOfficeTv:saveToXMLFile(xmlFile, key, usedModNames)
    if self.officeTv ~= nil then
        xmlFile:setValue(key .. "#channel", self.officeTv.channel)
    end
end

function PlaceableOfficeTv:loadFromXMLFile(xmlFile, key)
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
        setVisibility(tv.node, channel ~= nil)
        if forecast ~= nil then
            setVisibility(forecast, channel ~= nil and channel.hasForecast)
        end
    end
    if channel == nil then
        return
    end
    local index = math.floor((g_time - (tv.sinceMs or 0)) / (PlaceableOfficeTv.SECONDS * 1000)) % #channel.pictures + 1
    local filename = channel.pictures[index]
    if filename == tv.shown or not (now or tv.switch:getPlayerDistance() < PlaceableOfficeTv.DISTANCE) then
        return
    end
    tv.shown = filename
    setMaterial(tv.node, setMaterialDiffuseMapFromFile(getMaterial(tv.node, 0), filename, true, true, false), 0)
end
