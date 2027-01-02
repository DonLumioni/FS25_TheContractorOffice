-- Shows the player's own company logo from The Contractor (by Ozz), read
-- through that mod while the game runs. Without The Contractor, or without a
-- logo of the player's own, everything keeps the generic badge.
--
-- The pictures the logo goes on are in i3d/officeOverlay.i3d. Each <face> in
-- an item's XML places one of them on the item.
PlaceableOfficeLogo = {}
PlaceableOfficeLogo.OVERLAY = "i3d/officeOverlay.i3d"
-- The order of the shapes in officeOverlay.i3d.
PlaceableOfficeLogo.SHAPES = { generic = 0, logo = 1, logoTurned = 2, ppe = 3, ppeTurned = 4, locker = 5, lockerTurned = 6, landFill = 7, landEdge = 8, screen = 9, keyPanel = 10, keyText = 11,
    mugGeneric = 12, mugLogo = 13, mugLogoTurned = 14, flareGeneric = 15, flareLogo = 16, flareLogoTurned = 17 }
-- Every logo surface comes in two versions, one with the picture turned over.
-- Players' logo files need the turned one (seen in game with 0.1.3.0).
PlaceableOfficeLogo.TURNED = true

function PlaceableOfficeLogo.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeLogo.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeLogo"
    schema:register(XMLValueType.NODE_INDEX, key .. "#root", "Node the faces are placed under")
    schema:register(XMLValueType.NODE_INDEX, key .. "#genericNode", "Part of the item that shows the generic badge")
    schema:register(XMLValueType.STRING, key .. ".face(?)#shape", "Shape in officeOverlay.i3d")
    schema:register(XMLValueType.STRING, key .. ".face(?)#show", "always, player or generic")
    schema:register(XMLValueType.STRING, key .. ".face(?)#translation", "x y z in metres")
    schema:register(XMLValueType.STRING, key .. ".face(?)#rotation", "x y z in degrees")
    schema:register(XMLValueType.STRING, key .. ".face(?)#scale", "x y z")
end

function PlaceableOfficeLogo.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeLogo", PlaceableOfficeLogo.updateOfficeLogo)
end

function PlaceableOfficeLogo.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeLogo)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeLogo)
    SpecializationUtil.registerEventListener(placeableType, "onOwnerChanged", PlaceableOfficeLogo)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeLogo)
end

-- The player's logo file, or nil. The Contractor picks between the save's
-- own logo and the shared one; its placeholder doesn't count.
function PlaceableOfficeLogo.getFilename()
    local contractor = FS25_TheContractor
    local logo = contractor ~= nil and contractor.TCCompanyLogo or nil
    if logo == nil or logo.getFilename == nil or logo.getDefaultFilename == nil then
        return nil
    end
    local ok, filename, default = pcall(function()
        return logo.getFilename(), logo.getDefaultFilename()
    end)
    if not ok or filename == nil or filename == default or not fileExists(filename) then
        return nil
    end
    return filename
end

local function numbers(text, default)
    local values = {}
    for value in string.gmatch(text or default, "%S+") do
        table.insert(values, tonumber(value))
    end
    return values[1], values[2], values[3]
end

function PlaceableOfficeLogo:onLoad(savegame)
    self.officeLogoFaces = {}
    if not self.isClient then
        return
    end
    self.officeLogoGenericNode = self.xmlFile:getValue("placeable.officeLogo#genericNode", nil, self.components, self.i3dMappings)
    local parent = self.xmlFile:getValue("placeable.officeLogo#root", nil, self.components, self.i3dMappings)
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(PlaceableOfficeLogo.OVERLAY, self.baseDirectory), false, false)
    if parent == nil or overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the logo surfaces")
        return
    end
    self.officeLogoRequestId = requestId
    local shapes = getChildAt(overlay, 0)
    self.xmlFile:iterate("placeable.officeLogo.face", function(_, key)
        local name = self.xmlFile:getValue(key .. "#shape")
        local show = self.xmlFile:getValue(key .. "#show") or "always"
        if show == "player" and PlaceableOfficeLogo.TURNED then
            name = name .. "Turned"
        end
        local index = PlaceableOfficeLogo.SHAPES[name]
        if index ~= nil then
            local node = clone(getChildAt(shapes, index), false, false, false)
            -- turned about the upright axis by its own node, then tilted
            local turn = createTransformGroup("logoTurn")
            link(parent, turn)
            link(turn, node)
            local rx, ry, rz = numbers(self.xmlFile:getValue(key .. "#rotation"), "0 0 0")
            setTranslation(turn, numbers(self.xmlFile:getValue(key .. "#translation"), "0 0 0"))
            setRotation(turn, 0, math.rad(ry), 0)
            setRotation(node, math.rad(rx), 0, math.rad(rz))
            setScale(node, numbers(self.xmlFile:getValue(key .. "#scale"), "1 1 1"))
            table.insert(self.officeLogoFaces, { node = node, show = show, material = getMaterial(node, 0) })
        end
    end)
    delete(overlay)
    self:updateOfficeLogo()
end

function PlaceableOfficeLogo:onFinalizePlacement()
    self:updateOfficeLogo()
    g_messageCenter:subscribe(MessageType.PLAYER_FARM_CHANGED, self.updateOfficeLogo, self)
    g_messageCenter:subscribe(MessageType.PLAYER_CREATED, self.updateOfficeLogo, self)
end

function PlaceableOfficeLogo:onOwnerChanged()
    self:updateOfficeLogo()
end

function PlaceableOfficeLogo:onDelete()
    g_messageCenter:unsubscribeAll(self)
    if self.officeLogoRequestId ~= nil then
        g_i3DManager:releaseSharedI3DFile(self.officeLogoRequestId)
        self.officeLogoRequestId = nil
    end
end

-- Logo files are read on each player's own computer, so in multiplayer a
-- player's logo only goes on their own farm's items.
function PlaceableOfficeLogo:updateOfficeLogo()
    if self.officeLogoFaces == nil then
        return
    end
    local filename = nil
    if #self.officeLogoFaces > 0 and (self.propertyState == PlaceablePropertyState.CONSTRUCTION_PREVIEW
        or self:getOwnerFarmId() == g_currentMission:getFarmId()) then
        filename = PlaceableOfficeLogo.getFilename()
    end
    for _, face in ipairs(self.officeLogoFaces) do
        if face.show == "player" and filename ~= nil and filename ~= face.filename then
            setMaterial(face.node, setMaterialDiffuseMapFromFile(face.material, filename, true, true, false), 0)
            face.filename = filename
        end
        setVisibility(face.node, face.show == "always" or (face.show == "player") == (filename ~= nil))
    end
    if self.officeLogoGenericNode ~= nil then
        setVisibility(self.officeLogoGenericNode, filename == nil)
    end
end
