-- The machine key board: a shortcut to the workshop. The prompt in front of it
-- opens the game's own workshop screen with every machine of the farm, wherever
-- it is parked, so no workshop area is needed. With Advanced Damage System and a
-- workshop of the farm's own, it opens that mod's workshop management instead.
PlaceableOfficeWorkshop = {}

local OfficeWorkshopActivatable = {}
local OfficeWorkshopActivatable_mt = Class(OfficeWorkshopActivatable)

function PlaceableOfficeWorkshop.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeWorkshop.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeWorkshop#triggerNode", "Where the player gets the prompt")
end

function PlaceableOfficeWorkshop.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "officeWorkshopTriggerCallback", PlaceableOfficeWorkshop.officeWorkshopTriggerCallback)
end

function PlaceableOfficeWorkshop.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeWorkshop)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeWorkshop)
end

function PlaceableOfficeWorkshop:onLoad(savegame)
    if not self.isClient then
        return
    end
    self.officeWorkshopActivatable = OfficeWorkshopActivatable.new(self)
    self.officeWorkshopTrigger = self.xmlFile:getValue("placeable.officeWorkshop#triggerNode", nil, self.components, self.i3dMappings)
    if self.officeWorkshopTrigger ~= nil then
        addTrigger(self.officeWorkshopTrigger, "officeWorkshopTriggerCallback", self)
    end
end

function PlaceableOfficeWorkshop:onDelete()
    if self.officeWorkshopActivatable ~= nil then
        g_currentMission.activatableObjectsSystem:removeActivatable(self.officeWorkshopActivatable)
    end
    if self.officeWorkshopTrigger ~= nil then
        removeTrigger(self.officeWorkshopTrigger)
        self.officeWorkshopTrigger = nil
    end
end

function PlaceableOfficeWorkshop:officeWorkshopTriggerCallback(triggerId, otherId, onEnter, onLeave, onStay)
    if (onEnter or onLeave) and g_localPlayer ~= nil and otherId == g_localPlayer.rootNode then
        if onEnter then
            g_currentMission.activatableObjectsSystem:addActivatable(self.officeWorkshopActivatable)
        else
            g_currentMission.activatableObjectsSystem:removeActivatable(self.officeWorkshopActivatable)
        end
    end
end

-- Every machine of the farm that the game lists as one.
function PlaceableOfficeWorkshop.getVehicles(farmId)
    local vehicles = {}
    for _, vehicle in ipairs(g_currentMission.vehicleSystem.vehicles) do
        if vehicle:getOwnerFarmId() == farmId and vehicle:getShowInVehiclesOverview() then
            table.insert(vehicles, vehicle)
        end
    end
    table.sort(vehicles, function(a, b)
        return a.rootNode < b.rootNode
    end)
    return vehicles
end

-- Opens Advanced Damage System's workshop management. Returns false without
-- that mod, or without a workshop that it can manage.
function PlaceableOfficeWorkshop.openDamageSystem(farmId)
    local ads = FS25_AdvancedDamageSystem
    local own, dialog = ads ~= nil and ads.ADS_OwnWorkshop or nil, ads ~= nil and ads.ADS_WorkshopDialog or nil
    if own == nil or own.canManageSite == nil or dialog == nil or dialog.showManagement == nil then
        return false
    end
    for _, building in ipairs(g_currentMission.placeableSystem.placeables) do
        local point = building.spec_workshop ~= nil and building.spec_workshop.sellingPoint or nil
        if point ~= nil and own.canManageSite(building, point, farmId) then
            dialog.showManagement(building, point, farmId)
            return true
        end
    end
    return false
end

-- The game's workshop screen, for a workshop that has all the farm's machines
-- in front of it.
function PlaceableOfficeWorkshop.openWorkshop(farmId)
    local point = VehicleSellingPoint.new()
    point.ownWorkshop = true
    point.mobileWorkshop = false
    point.ownerFarmId = farmId
    point.determineCurrentVehicles = function()
        return PlaceableOfficeWorkshop.getVehicles(farmId)
    end
    point:openMenu()
end

function OfficeWorkshopActivatable.new(placeable)
    local self = setmetatable({}, OfficeWorkshopActivatable_mt)
    self.placeable = placeable
    self.activateText = "Open the workshop"
    return self
end

function OfficeWorkshopActivatable:getIsActivatable()
    local farmId = g_currentMission:getFarmId()
    return farmId ~= FarmManager.SPECTATOR_FARM_ID and farmId == self.placeable:getOwnerFarmId() and not g_localPlayer:getIsInVehicle()
end

function OfficeWorkshopActivatable:run()
    if g_guidedTourManager:getIsTourRunning() then
        InfoDialog.show(g_i18n:getText("guidedTour_feature_deactivated"))
        return
    end
    local farmId = g_currentMission:getFarmId()
    local ok, opened = pcall(PlaceableOfficeWorkshop.openDamageSystem, farmId)
    if not ok then
        Logging.warning("TheContractorOffice: could not open the Advanced Damage System workshop: %s", tostring(opened))
    end
    if not ok or not opened then
        PlaceableOfficeWorkshop.openWorkshop(farmId)
    end
end
