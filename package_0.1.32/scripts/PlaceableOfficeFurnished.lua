-- An office that is sold with its furniture. When it is bought, the pieces listed
-- in the item's XML are placed inside it as ordinary items of the same farm: their
-- screens are live, and each one can be moved, sold or given another colour.
-- When the office is sold, the pieces that still stand where they came go with it.
PlaceableOfficeFurnished = {}
PlaceableOfficeFurnished.DELAY = 1000 -- ms, so that the ground is level and the office stands still first
PlaceableOfficeFurnished.REACH = 0.1  -- m, how far a piece may be from its place and still count as unmoved

function PlaceableOfficeFurnished.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeFurnished.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeFurniture.item(?)"
    schema:register(XMLValueType.STRING, key .. "#filename", "XML file of the piece, in this mod")
    schema:register(XMLValueType.STRING, key .. "#translation", "x y z in metres, from the middle of the office")
    schema:register(XMLValueType.FLOAT, key .. "#turn", "Turn in degrees")
end

function PlaceableOfficeFurnished.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "getOfficeFurniture", PlaceableOfficeFurnished.getOfficeFurniture)
    SpecializationUtil.registerFunction(placeableType, "placeOfficeFurniture", PlaceableOfficeFurnished.placeOfficeFurniture)
end

function PlaceableOfficeFurnished.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeFurnished)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeFurnished)
    SpecializationUtil.registerEventListener(placeableType, "onSell", PlaceableOfficeFurnished)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeFurnished)
end

function PlaceableOfficeFurnished:onLoad(savegame)
    local pieces = {}
    self.xmlFile:iterate("placeable.officeFurniture.item", function(_, key)
        local name = self.xmlFile:getValue(key .. "#filename")
        local x, y, z = string.match(self.xmlFile:getValue(key .. "#translation") or "", "^(%S+) (%S+) (%S+)$")
        if name ~= nil and tonumber(x) ~= nil and tonumber(y) ~= nil and tonumber(z) ~= nil then
            local filename = Utils.getFilename(name, self.baseDirectory)
            table.insert(pieces, { filename = filename, x = tonumber(x), y = tonumber(y), z = tonumber(z), turn = math.rad(self.xmlFile:getValue(key .. "#turn") or 0) })
        else
            Logging.warning("The Contractor Office: furniture '%s' is not complete", key)
        end
    end)
    self.officeFurniture = pieces
end

function PlaceableOfficeFurnished:onDelete()
    self.officeFurniture = nil
end

-- Only a new office gets its furniture. One from a savegame has its pieces in that savegame.
function PlaceableOfficeFurnished:onFinalizePlacement()
    if not self.isServer or self.isLoadedFromSavegame or self.isPreplaced or self.officeFurniture == nil then
        return
    end
    Timer.createOneshot(PlaceableOfficeFurnished.DELAY, function()
        if self.officeFurniture ~= nil then
            self:placeOfficeFurniture()
        end
    end)
end

-- Where each piece belongs in the world.
function PlaceableOfficeFurnished:getOfficeFurniture()
    local list = {}
    for _, piece in ipairs(self.officeFurniture or {}) do
        local x, y, z = localToWorld(self.rootNode, piece.x, piece.y, piece.z)
        local dx, _, dz = localDirectionToWorld(self.rootNode, math.sin(piece.turn), 0, math.cos(piece.turn))
        table.insert(list, { filename = piece.filename, x = x, y = y, z = z, turn = MathUtil.getYRotationFromDirection(dx, dz) })
    end
    return list
end

-- One piece after the other. A piece that cannot be loaded is left out.
function PlaceableOfficeFurnished:placeOfficeFurniture()
    local list = self:getOfficeFurniture()
    local farmId = self:getOwnerFarmId()
    local index = 0
    local placeNext
    local function onLoaded(_, placeable, loadingState)
        if loadingState == PlaceableLoadingState.OK and placeable ~= nil then
            placeable:finalizePlacement()
        else
            Logging.warning("The Contractor Office: could not place '%s'", tostring(list[index].filename))
            if placeable ~= nil then
                placeable:delete()
            end
        end
        placeNext()
    end
    placeNext = function()
        index = index + 1
        local piece = list[index]
        if piece == nil then
            return
        end
        local storeItem = g_storeManager:getItemByXMLFilename(piece.filename)
        if storeItem == nil then
            Logging.warning("The Contractor Office: '%s' is not in the shop", tostring(piece.filename))
            return placeNext()
        end
        local data = PlaceableLoadingData.new()
        data:setStoreItem(storeItem)
        data:setPosition(piece.x, piece.y, piece.z)
        data:setRotation(0, piece.turn, 0)
        data:setOwnerFarmId(farmId)
        -- a rug that comes with an office has any of its colours
        local rugColours = storeItem.configurations ~= nil and storeItem.configurations["officeRug"] or nil
        if rugColours ~= nil and #rugColours > 0 then
            data:setConfigurations({ officeRug = math.random(#rugColours) })
        end
        data:load(onLoaded, PlaceableOfficeFurnished)
    end
    placeNext()
end

function PlaceableOfficeFurnished:onSell()
    if not self.isServer then
        return
    end
    local reach = PlaceableOfficeFurnished.REACH
    local farmId = self:getOwnerFarmId()
    local leaving = {}
    for _, piece in ipairs(self:getOfficeFurniture()) do
        for _, placeable in ipairs(g_currentMission.placeableSystem.placeables) do
            if placeable ~= self and leaving[placeable] == nil and placeable.rootNode ~= nil and placeable.configFileName == piece.filename and placeable:getOwnerFarmId() == farmId then
                local x, y, z = getWorldTranslation(placeable.rootNode)
                if math.abs(x - piece.x) < reach and math.abs(y - piece.y) < 1 and math.abs(z - piece.z) < reach then
                    leaving[placeable] = true
                    break
                end
            end
        end
    end
    -- not while the game is still busy selling the office itself
    Timer.createOneshot(100, function()
        for placeable in pairs(leaving) do
            if placeable.rootNode ~= nil and not placeable.isDeleted then
                placeable:delete()
            end
        end
    end)
end
