-- One door sign with a choice of wording: shows the plate that was picked under customise.
PlaceableOfficeSign = {}

function PlaceableOfficeSign.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeSign.initSpecialization()
    g_placeableConfigurationManager:addConfigurationType("officeWording", "Wording", nil, PlaceableConfigurationItem)
end

function PlaceableOfficeSign.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeSign.plate(?)#node", "Plate of one wording, in the order of the choices")
end

function PlaceableOfficeSign.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeSign)
end

function PlaceableOfficeSign:onLoad(savegame)
    local chosen = self.configurations ~= nil and self.configurations["officeWording"] or 1
    local index = 0
    self.xmlFile:iterate("placeable.officeSign.plate", function(_, key)
        index = index + 1
        local node = self.xmlFile:getValue(key .. "#node", nil, self.components, self.i3dMappings)
        if node ~= nil then
            setVisibility(node, index == chosen)
        end
    end)
end
