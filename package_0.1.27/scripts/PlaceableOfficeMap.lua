-- Puts the current map's overview picture on the board.
PlaceableOfficeMap = {}

function PlaceableOfficeMap.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeMap.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeMap#node", "Face that shows the map")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeMap#lineNode", "Line piece copied along field edges")
    schema:register(XMLValueType.FLOAT, basePath .. ".officeMap#board", "Width of the map face", 1.4)
    schema:register(XMLValueType.FLOAT, basePath .. ".officeMap#centre", "Height of the map centre", 1.61)
    schema:register(XMLValueType.FLOAT, basePath .. ".officeMap#lineZ", "Depth of the field lines", 0.0215)
end

function PlaceableOfficeMap.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeMap)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeMap)
end

function PlaceableOfficeMap:onLoad(savegame)
    self.officeMapLine = self.xmlFile:getValue("placeable.officeMap#lineNode", nil, self.components, self.i3dMappings)
    if self.officeMapLine ~= nil then
        setVisibility(self.officeMapLine, false)
    end
    self.officeMapBoard = self.xmlFile:getValue("placeable.officeMap#board", 1.4)
    self.officeMapCentre = self.xmlFile:getValue("placeable.officeMap#centre", 1.61)
    self.officeMapLineZ = self.xmlFile:getValue("placeable.officeMap#lineZ", 0.0215)
    if not self.isClient then
        return
    end
    local node = self.xmlFile:getValue("placeable.officeMap#node", nil, self.components, self.i3dMappings)
    local filename = g_currentMission.mapImageFilename
    if node == nil or filename == nil then
        Logging.info("TheContractorOffice: no map picture found (node %s, file %s)", tostring(node), tostring(filename))
        return
    end
    local material = setMaterialDiffuseMapFromFile(getMaterial(node, 0), filename, true, false, false)
    setMaterial(node, material, 0)
end

-- Draws the outline of every field on upright maps.
function PlaceableOfficeMap:onFinalizePlacement()
    local template = self.officeMapLine
    local size = g_currentMission.terrainSize
    if not self.isClient or template == nil or size == nil or g_fieldManager == nil then
        return
    end
    local board, centre = self.officeMapBoard, self.officeMapCentre
    local parent = getParent(template)
    local count = 0
    for _, field in pairs(g_fieldManager.fields) do
        local points = field.getPolygonPoints ~= nil and field:getPolygonPoints() or field.polygonPoints
        for i = 1, points ~= nil and #points or 0 do
            local ax, _, az = getWorldTranslation(points[i])
            local bx, _, bz = getWorldTranslation(points[i % #points + 1])
            local x1, y1 = ax / size * board, centre - az / size * board
            local x2, y2 = bx / size * board, centre - bz / size * board
            local length = math.sqrt((x2 - x1) ^ 2 + (y2 - y1) ^ 2)
            if length > 0.001 and count < 3000 then
                local line = clone(template, false, false, false)
                link(parent, line)
                setTranslation(line, (x1 + x2) / 2, (y1 + y2) / 2, self.officeMapLineZ)
                setRotation(line, 0, 0, math.atan2(y2 - y1, x2 - x1))
                setScale(line, length, 1, 1)
                setVisibility(line, true)
                count = count + 1
            end
        end
    end
    Logging.info("TheContractorOffice: drew %d field edges on the wall map", count)
end
