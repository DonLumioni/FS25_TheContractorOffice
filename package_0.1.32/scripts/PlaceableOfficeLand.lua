-- Colours in the land the player's farm owns on the wall map and the map
-- tables, numbers the fields, and redraws it whenever land is bought or sold.
PlaceableOfficeLand = {}
PlaceableOfficeLand.OVERLAY = "i3d/officeOverlay.i3d"
PlaceableOfficeLand.FILL = 7      -- shapes in officeOverlay.i3d
PlaceableOfficeLand.EDGE = 8
PlaceableOfficeLand.KEY_PANEL = 10
PlaceableOfficeLand.KEY_TEXT = 11
PlaceableOfficeLand.KEY_SIZE = { 0.30, 0.062 }  -- as a share of the map's width
PlaceableOfficeLand.CELLS = 192   -- the map is checked in this many steps each way
PlaceableOfficeLand.MAX_PIECES = 4000
-- Field numbers use the letters in officeWeather.i3d, listed in
-- PlaceableOfficeWeather.LETTERS. Sizes are shares of the map's width.
PlaceableOfficeLand.LETTERS = "i3d/officeWeather.i3d"
PlaceableOfficeLand.NUMBER_SIZE = { 0.011, 0.023 }  -- smallest and largest

function PlaceableOfficeLand.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeLand.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeLand#root", "Node the land is drawn under")
    schema:register(XMLValueType.FLOAT, basePath .. ".officeLand#board", "Width of the map face", 1.4)
    schema:register(XMLValueType.FLOAT, basePath .. ".officeLand#height", "Height of the map's centre", 1.61)
    schema:register(XMLValueType.FLOAT, basePath .. ".officeLand#depth", "Distance of an upright map from the wall", 0.0195)
    schema:register(XMLValueType.BOOL, basePath .. ".officeLand#flat", "Map lies flat on a table", false)
end

function PlaceableOfficeLand.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeLand", PlaceableOfficeLand.updateOfficeLand)
end

function PlaceableOfficeLand.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeLand)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeLand)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeLand)
end

function PlaceableOfficeLand:onLoad(savegame)
    if not self.isClient then
        return
    end
    local parent = self.xmlFile:getValue("placeable.officeLand#root", nil, self.components, self.i3dMappings)
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(PlaceableOfficeLand.OVERLAY, self.baseDirectory), false, false)
    if parent == nil or overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the land surfaces")
        return
    end
    self.officeLandRequestId = requestId
    local flat = self.xmlFile:getValue("placeable.officeLand#flat", false)
    local height = self.xmlFile:getValue("placeable.officeLand#height", 1.61)
    local root = createTransformGroup("ownedLand")
    link(parent, root)
    if flat then
        setTranslation(root, 0, height, 0)
        setRotation(root, -math.pi / 2, 0, 0)
    else
        setTranslation(root, 0, height, self.xmlFile:getValue("placeable.officeLand#depth", 0.0195))
    end
    local shapes = getChildAt(overlay, 0)
    local function template(index)
        local node = clone(getChildAt(shapes, index), false, false, false)
        link(root, node)
        setVisibility(node, false)
        return node
    end
    self.officeLand = { root = root, board = self.xmlFile:getValue("placeable.officeLand#board", 1.4), pieces = {},
        fill = template(PlaceableOfficeLand.FILL), edge = template(PlaceableOfficeLand.EDGE) }
    -- the key in the bottom left corner: a panel, a patch of the land's green and "Our farmland"
    local board, size = self.officeLand.board, PlaceableOfficeLand.KEY_SIZE
    local x, y = (0.02 + size[1] / 2 - 0.5) * board, (0.02 + size[2] / 2 - 0.5) * board
    local function keyPart(index, left, depth, width, height)
        local node = template(index)
        setTranslation(node, x + left * board, y, depth)
        setScale(node, width * board, height * board, 1)
        setVisibility(node, true)
    end
    keyPart(PlaceableOfficeLand.EDGE, 0, 0.0030, size[1] + 0.006, size[2] + 0.006)
    keyPart(PlaceableOfficeLand.KEY_PANEL, 0, 0.0036, 1, 1)
    keyPart(PlaceableOfficeLand.EDGE, 0.036 - size[1] / 2, 0.0042, 0.044, 0.034)
    keyPart(PlaceableOfficeLand.KEY_PANEL, 0.036 - size[1] / 2, 0.0048, 0.038 / size[1], 0.028 / size[2])
    keyPart(PlaceableOfficeLand.FILL, 0.036 - size[1] / 2, 0.0054, 0.038, 0.028)
    keyPart(PlaceableOfficeLand.KEY_TEXT, 0, 0.0042, 1, 1)
    self.officeLand.panel = template(PlaceableOfficeLand.KEY_PANEL)
    self.officeLand.ink = getMaterial(getChildAt(shapes, PlaceableOfficeLand.KEY_TEXT), 0)
    delete(overlay)
    local letters, lettersRequestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(PlaceableOfficeLand.LETTERS, self.baseDirectory), false, false)
    if letters ~= nil and letters ~= 0 then
        self.officeLand.letters = letters
        self.officeLandLettersRequestId = lettersRequestId
    end
end

function PlaceableOfficeLand:onFinalizePlacement()
    if self.officeLand == nil then
        return
    end
    g_messageCenter:subscribe(MessageType.FARMLAND_OWNER_CHANGED, self.updateOfficeLand, self)
    g_messageCenter:subscribe(MessageType.PLAYER_FARM_CHANGED, self.updateOfficeLand, self)
    g_messageCenter:subscribe(MessageType.PLAYER_CREATED, self.updateOfficeLand, self)
    self:updateOfficeLand()
end

function PlaceableOfficeLand:onDelete()
    g_messageCenter:unsubscribeAll(self)
    if self.officeLand ~= nil and self.officeLand.letters ~= nil then
        delete(self.officeLand.letters)
        self.officeLand.letters = nil
    end
    if self.officeLandLettersRequestId ~= nil then
        g_i3DManager:releaseSharedI3DFile(self.officeLandLettersRequestId)
        self.officeLandLettersRequestId = nil
    end
    if self.officeLandRequestId ~= nil then
        g_i3DManager:releaseSharedI3DFile(self.officeLandRequestId)
        self.officeLandRequestId = nil
    end
end

-- Which farmland each square of the map is in. It never changes during a
-- game, so all the maps share it.
function PlaceableOfficeLand.getGrid()
    local size = g_currentMission.terrainSize
    if g_farmlandManager == nil or size == nil then
        return nil
    end
    local grid = PlaceableOfficeLand.grid
    if grid ~= nil and grid.mission == g_currentMission then
        return grid
    end
    local count = PlaceableOfficeLand.CELLS
    grid = { mission = g_currentMission, ids = {} }
    local seen, found = {}, false
    for row = 1, count do
        local line = {}
        for column = 1, count do
            local x, z = ((column - 0.5) / count - 0.5) * size, ((row - 0.5) / count - 0.5) * size
            local id = g_farmlandManager:getFarmlandIdAtWorldPosition(x, z) or 0
            line[column] = id
            if id ~= 0 and not seen[id] then
                seen[id], found = true, true
                table.insert(grid.ids, id)
            end
        end
        grid[row] = line
    end
    if not found then
        return nil
    end
    table.sort(grid.ids)
    PlaceableOfficeLand.grid = grid
    return grid
end

-- The owned squares joined into as few rectangles as is simple, and the
-- lines round the outside. Both as column, row, width and height in squares.
function PlaceableOfficeLand.getPieces(grid, owned)
    local count = PlaceableOfficeLand.CELLS
    local function isOwned(row, column)
        local line = grid[row]
        return line ~= nil and line[column] ~= nil and owned[line[column]] == true
    end
    local fills, open = {}, {}
    for row = 1, count do
        local nextOpen, column = {}, 1
        while column <= count do
            if isOwned(row, column) then
                local first = column
                while isOwned(row, column + 1) do
                    column = column + 1
                end
                local key = first * 1000 + column
                local piece = open[key]
                if piece ~= nil then
                    piece[4] = piece[4] + 1
                else
                    piece = { first - 1, row - 1, column - first + 1, 1 }
                    table.insert(fills, piece)
                end
                nextOpen[key] = piece
            end
            column = column + 1
        end
        open = nextOpen
    end
    local edges = {}
    for line = 0, count do
        local across, down = nil, nil
        for step = 1, count + 1 do
            if step <= count and isOwned(line, step) ~= isOwned(line + 1, step) then
                across = across or step
            elseif across ~= nil then
                table.insert(edges, { across - 1, line, step - across, 0 })
                across = nil
            end
            if step <= count and isOwned(step, line) ~= isOwned(step, line + 1) then
                down = down or step
            elseif down ~= nil then
                table.insert(edges, { line, down - 1, 0, step - down })
                down = nil
            end
        end
    end
    return fills, edges
end

-- Every field's number, where it goes and the room it has, in shares of the
-- map's width from its middle.
function PlaceableOfficeLand.getFields()
    local size, fields = g_currentMission.terrainSize, {}
    if g_fieldManager == nil or g_fieldManager.fields == nil or size == nil then
        return fields
    end
    for _, field in pairs(g_fieldManager.fields) do
        local ok, item = pcall(function()
            local points = field.getPolygonPoints ~= nil and field:getPolygonPoints() or field.polygonPoints or {}
            local x1, x2, z1, z2 = math.huge, -math.huge, math.huge, -math.huge
            for _, point in ipairs(points) do
                local x, _, z = getWorldTranslation(point)
                x1, x2, z1, z2 = math.min(x1, x), math.max(x2, x), math.min(z1, z), math.max(z2, z)
            end
            if x1 >= x2 or z1 >= z2 then
                return nil
            end
            local x, z = nil, nil
            if field.getCenterOfFieldWorldPosition ~= nil then
                x, z = field:getCenterOfFieldWorldPosition()
            end
            x, z = x or (x1 + x2) / 2, z or (z1 + z2) / 2
            local name = field.getName ~= nil and field:getName() or field.getId ~= nil and field:getId() or nil
            local farmlandId = field.farmland ~= nil and field.farmland.id or g_farmlandManager:getFarmlandIdAtWorldPosition(x, z)
            return { name = tostring(name or farmlandId), farmlandId = farmlandId, x = x / size, y = -z / size,
                width = (x2 - x1) / size, height = (z2 - z1) / size }
        end)
        if ok and item ~= nil then
            table.insert(fields, item)
        end
    end
    return fields
end

-- Numbers every field: white on dark green for the farm's own, black on cream
-- for the rest. A field can be its own piece of land, not owned with the yard.
function PlaceableOfficeLand.drawNumbers(land, fields, owned)
    local alphabet = PlaceableOfficeWeather ~= nil and PlaceableOfficeWeather.LETTERS or nil
    if land.letters == nil or alphabet == nil then
        return
    end
    local index = {}
    for i, letter in ipairs(alphabet) do
        index[letter[1]] = i
    end
    local shapes, board, key = getChildAt(land.letters, 0), land.board, PlaceableOfficeLand.KEY_SIZE
    local function add(node, x, y, depth, width, height)
        link(land.root, node)
        setTranslation(node, x * board, y * board, depth)
        setScale(node, width * board, height * board, 1)
        setVisibility(node, true)
        table.insert(land.pieces, node)
    end
    local ownFields = 0
    for _, field in ipairs(fields) do
        local line, width = {}, 0
        for letter in string.gmatch(field.name, "[%z\1-\127\194-\244][\128-\191]*") do
            local i = index[letter]
            if i ~= nil then
                table.insert(line, { i, width })
            end
            width = width + (i ~= nil and alphabet[i][2] or PlaceableOfficeWeather.SPACE)
        end
        local smallest, largest = PlaceableOfficeLand.NUMBER_SIZE[1], PlaceableOfficeLand.NUMBER_SIZE[2]
        local size = math.max(smallest, math.min(largest, field.height * 0.5, field.width * 0.75 / (width + 0.9)))
        local plateWidth, plateHeight = (width + 0.9) * size, size * 1.7
        local isOnMap = math.abs(field.x) + plateWidth / 2 < 0.5 and math.abs(field.y) + plateHeight / 2 < 0.5
        local isOnKey = field.x - plateWidth / 2 < key[1] + 0.03 - 0.5 and field.y - plateHeight / 2 < key[2] + 0.03 - 0.5
        if #line > 0 and isOnMap and not isOnKey and #land.pieces < PlaceableOfficeLand.MAX_PIECES then
            local isOwned = owned[field.farmlandId] == true
            add(clone(land.edge, false, false, false), field.x, field.y, 0.0030, plateWidth, plateHeight)
            if isOwned then
                ownFields = ownFields + 1
            else
                -- the key's panel is as big as the key, not one by one
                local border = size * 0.16
                add(clone(land.panel, false, false, false), field.x, field.y, 0.0040, (plateWidth - border) / key[1], (plateHeight - border) / key[2])
            end
            for _, item in ipairs(line) do
                local node = clone(getChildAt(shapes, PlaceableOfficeWeather.FIRST_LETTER + item[1] - 1), false, false, false)
                if not isOwned then
                    setMaterial(node, land.ink, 0)
                end
                add(node, field.x + (item[2] - width / 2) * size, field.y - size / 2, 0.0050, size, size)
            end
        end
    end
    Logging.info("TheContractorOffice: numbered the fields on the map, %d of %d are on owned land", ownFields, #fields)
end

function PlaceableOfficeLand:updateOfficeLand()
    local land = self.officeLand
    local grid = land ~= nil and PlaceableOfficeLand.getGrid() or nil
    if grid == nil then
        return
    end
    local farmId = g_currentMission:getFarmId()
    local owned, names = {}, {}
    if farmId ~= nil and farmId ~= 0 then
        for _, id in ipairs(grid.ids) do
            if g_farmlandManager:getFarmlandOwner(id) == farmId then
                owned[id] = true
                table.insert(names, id)
            end
        end
    end
    local fields = PlaceableOfficeLand.getFields()
    local signature = table.concat(names, " ") .. "/" .. #fields
    if signature == land.signature then
        return
    end
    land.signature = signature
    for _, node in ipairs(land.pieces) do
        delete(node)
    end
    land.pieces = {}
    local fills, edges = PlaceableOfficeLand.getPieces(grid, owned)
    local cell = land.board / PlaceableOfficeLand.CELLS
    local width = land.board * 0.003
    local function draw(template, piece, depth, extra)
        if #land.pieces >= PlaceableOfficeLand.MAX_PIECES then
            return
        end
        local node = clone(template, false, false, false)
        link(land.root, node)
        setTranslation(node, (piece[1] + piece[3] / 2) * cell - land.board / 2, land.board / 2 - (piece[2] + piece[4] / 2) * cell, depth)
        setScale(node, piece[3] * cell + extra, piece[4] * cell + extra, 1)
        setVisibility(node, true)
        table.insert(land.pieces, node)
    end
    for _, piece in ipairs(edges) do
        draw(land.edge, piece, 0.001, width)
    end
    for _, piece in ipairs(fills) do
        draw(land.fill, piece, 0, 0)
    end
    PlaceableOfficeLand.drawNumbers(land, fields, owned)
    Logging.info("TheContractorOffice: %d fields and %d areas of owned land on the map (%d pieces)", #fields, #names, #land.pieces)
end
