-- Colour choices: swaps the picture on the chosen surfaces.
PlaceableOfficeColour = {}
PlaceableOfficeColour.KINDS = { { name = "officeLeather", title = "Leather colour" }, { name = "officeTimber", title = "Wood" }, { name = "officeCabinet", title = "Cupboard colour" }, { name = "officeWorktop", title = "Worktop" },
    { name = "officeCloth", title = "Cloth colour" }, { name = "officeStand", title = "Stand colour" }, { name = "officeWalls", title = "Outside walls" },
    { name = "officeRug", title = "Rug colour" } }

-- FS25_unlimitedColorConfigurations makes the game add its own paint colours to every colour
-- choice. We have no pictures for those, so our choices stay the ones in the building's XML.
local OfficeColourChoice = {}
Class(OfficeColourChoice, PlaceableConfigurationItemColor)

function OfficeColourChoice.postLoad(xmlFile, baseKey, baseDir, customEnvironment, isMod, configurationItems, storeItem, configName)
    PlaceableConfigurationItem.postLoad(xmlFile, baseKey, baseDir, customEnvironment, isMod, configurationItems, storeItem, configName)
    for _, item in ipairs(configurationItems) do
        if item.isDefault then
            return
        end
    end
    if #configurationItems > 0 then
        configurationItems[1].isDefault = true
        configurationItems[1].price = 0
    end
end

-- The number of the chosen picture: always one of the choices in the XML, whatever a save or
-- another mod asks for.
function PlaceableOfficeColour.getChoice(xmlFile, kind, chosen)
    local key = string.format("placeable.%sConfigurations.%sConfiguration", kind, kind)
    local default = 1
    local count = 0
    while xmlFile:hasProperty(string.format("%s(%d)", key, count)) do
        if xmlFile:getValue(string.format("%s(%d)#isDefault", key, count), false) then
            default = count + 1
        end
        count = count + 1
    end
    if chosen ~= nil and chosen >= 1 and chosen <= count then
        return chosen
    end
    return default
end

function PlaceableOfficeColour.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeColour.initSpecialization()
    for _, kind in ipairs(PlaceableOfficeColour.KINDS) do
        g_placeableConfigurationManager:addConfigurationType(kind.name, kind.title, nil, OfficeColourChoice)
    end
end

function PlaceableOfficeColour.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeColour.face(?)#node", "Coloured surface")
    schema:register(XMLValueType.STRING, basePath .. ".officeColour.face(?)#kind", "Which colour choice it follows")
    schema:register(XMLValueType.BOOL, basePath .. ".officeColour.face(?)#hasNormal", "Whether each choice has its own bumps too", false)
end

function PlaceableOfficeColour.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeColour)
end

function PlaceableOfficeColour:onLoad(savegame)
    if not self.isClient then
        return
    end
    self.xmlFile:iterate("placeable.officeColour.face", function(_, key)
        local node = self.xmlFile:getValue(key .. "#node", nil, self.components, self.i3dMappings)
        local kind = self.xmlFile:getValue(key .. "#kind")
        if node ~= nil and kind ~= nil then
            local index = PlaceableOfficeColour.getChoice(self.xmlFile, kind, self.configurations ~= nil and self.configurations[kind] or nil)
            local filename = Utils.getFilename("images/colour/" .. kind .. "_" .. index .. ".dds", self.baseDirectory)
            local material = setMaterialDiffuseMapFromFile(getMaterial(node, 0), filename, true, true, false)
            if self.xmlFile:getValue(key .. "#hasNormal", false) then
                local bumps = Utils.getFilename("images/colour/" .. kind .. "_" .. index .. "_normal.dds", self.baseDirectory)
                material = setMaterialNormalMapFromFile(material, bumps, true, false, false)
            end
            setMaterial(node, material, 0)
        end
    end)
end
