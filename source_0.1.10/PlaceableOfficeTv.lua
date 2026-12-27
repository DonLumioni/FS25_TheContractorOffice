-- Shows another picture on a television every hour of the game. The hour
-- picks the picture, so everybody on a server sees the same one.
PlaceableOfficeTv = {}

function PlaceableOfficeTv.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeTv.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeTv#node", "Shape with the picture")
    schema:register(XMLValueType.STRING, basePath .. ".officeTv.picture(?)#filename", "Picture in the mod, one for each hour in turn")
end

function PlaceableOfficeTv.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeTv", PlaceableOfficeTv.updateOfficeTv)
end

function PlaceableOfficeTv.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeTv)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeTv)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeTv)
end

function PlaceableOfficeTv:onLoad(savegame)
    if not self.isClient then
        return
    end
    local node = self.xmlFile:getValue("placeable.officeTv#node", nil, self.components, self.i3dMappings)
    local pictures = {}
    self.xmlFile:iterate("placeable.officeTv.picture", function(_, key)
        -- getFilename gives two values, and table.insert would take both
        local filename = Utils.getFilename(self.xmlFile:getValue(key .. "#filename"), self.baseDirectory)
        table.insert(pictures, filename)
    end)
    if node == nil or #pictures == 0 then
        return
    end
    self.officeTv = { node = node, pictures = pictures }
    self:updateOfficeTv()
end

function PlaceableOfficeTv:onFinalizePlacement()
    if self.officeTv ~= nil then
        g_messageCenter:subscribe(MessageType.HOUR_CHANGED, self.updateOfficeTv, self)
        self:updateOfficeTv()
    end
end

function PlaceableOfficeTv:onDelete()
    g_messageCenter:unsubscribeAll(self)
    self.officeTv = nil
end

function PlaceableOfficeTv:updateOfficeTv()
    local tv = self.officeTv
    local environment = g_currentMission ~= nil and g_currentMission.environment or nil
    if tv == nil or environment == nil then
        return
    end
    local hours = (environment.currentMonotonicDay or 0) * 24 + (environment.currentHour or 0)
    local index = hours % #tv.pictures + 1
    if index ~= tv.index then
        tv.index = index
        setMaterial(tv.node, setMaterialDiffuseMapFromFile(getMaterial(tv.node, 0), tv.pictures[index], true, true, false), 0)
    end
end
