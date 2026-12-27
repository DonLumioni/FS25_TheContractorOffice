-- Colour choices: swaps the picture on the chosen surfaces.
PlaceableOfficeColour = {}
PlaceableOfficeColour.KINDS = { { name = "officeLeather", title = "Leather colour" }, { name = "officeTimber", title = "Wood" }, { name = "officeCabinet", title = "Cupboard colour" }, { name = "officeWorktop", title = "Worktop" },
    { name = "officeCloth", title = "Cloth colour" }, { name = "officeStand", title = "Stand colour" } }

function PlaceableOfficeColour.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeColour.initSpecialization()
    for _, kind in ipairs(PlaceableOfficeColour.KINDS) do
        g_placeableConfigurationManager:addConfigurationType(kind.name, kind.title, nil, PlaceableConfigurationItemColor)
    end
end

function PlaceableOfficeColour.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeColour.face(?)#node", "Coloured surface")
    schema:register(XMLValueType.STRING, basePath .. ".officeColour.face(?)#kind", "Which colour choice it follows")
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
            local index = self.configurations ~= nil and self.configurations[kind] or 1
            local filename = Utils.getFilename("images/colour/" .. kind .. "_" .. index .. ".dds", self.baseDirectory)
            local material = setMaterialDiffuseMapFromFile(getMaterial(node, 0), filename, true, true, false)
            setMaterial(node, material, 0)
        end
    end)
end
