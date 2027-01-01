-- A workshop tab in the shop menu, so the workshop can be opened from anywhere.
-- With Advanced Damage System and a workshop of the farm's own, it opens that
-- mod's workshop management. Without either, it opens the game's own workshop
-- screen with all the farm's machines, as the machine key board does.
-- It was the separate mod "ADS Workshop (Shortcut)". Both use the same page
-- name, so there is only one tab if that mod is still installed.
OfficeWorkshopTab = {}
OfficeWorkshopTab.KEY = "pageADSWorkshopShortcut"
OfficeWorkshopTab.WAIT = 10000   -- how long to wait for the other mod's own shop page, in ms
OfficeWorkshopTab.DIRECTORY = g_currentModDirectory

local OfficeWorkshopTab_mt = Class(OfficeWorkshopTab, TabbedMenuFrameElement)

local function getDamageSystem()
    local ads = FS25_AdvancedDamageSystem
    local own, dialog = ads ~= nil and ads.ADS_OwnWorkshop or nil, ads ~= nil and ads.ADS_WorkshopDialog or nil
    if own == nil or own.canManageSite == nil or dialog == nil or dialog.showManagement == nil then
        return nil
    end
    return own, dialog
end

function OfficeWorkshopTab.new()
    local self = TabbedMenuFrameElement.new(nil, OfficeWorkshopTab_mt)
    self.hasCustomMenuButtons = true
    self.sites = {}
    self.index = 1
    self.isPending = false
    return self
end

-- The farm's workshops that Advanced Damage System can manage.
function OfficeWorkshopTab:refreshSites()
    self.sites = {}
    local own = getDamageSystem()
    if own ~= nil then
        local farmId = g_currentMission:getFarmId()
        for _, building in ipairs(g_currentMission.placeableSystem.placeables) do
            local point = building.spec_workshop ~= nil and building.spec_workshop.sellingPoint or nil
            if point ~= nil and own.canManageSite(building, point, farmId) then
                table.insert(self.sites, {building = building, point = point, name = building:getName() or "Workshop"})
            end
        end
        table.sort(self.sites, function(a, b)
            return a.name < b.name
        end)
    end
    self:updateButtons()
end

function OfficeWorkshopTab:updateButtons()
    local count = #self.sites
    if self.index > count then
        self.index = 1
    end
    local label = "All the farm's machines"
    if count > 0 then
        label = self.sites[self.index].name
        if count > 1 then
            label = string.format("%s  (%d/%d)", label, self.index, count)
        end
    end
    if self.siteLabel ~= nil then
        self.siteLabel:setText(label)
    end

    local buttons = {{inputAction = InputAction.MENU_BACK}}
    if g_currentMission:getFarmId() ~= FarmManager.SPECTATOR_FARM_ID then
        table.insert(buttons, {inputAction = InputAction.MENU_ACCEPT, text = "Open the workshop", callback = function()
            self:openWorkshop()
        end})
    end
    if count > 1 then
        table.insert(buttons, {inputAction = InputAction.MENU_ACTIVATE, text = "Next workshop", callback = function()
            self.index = self.index % #self.sites + 1
            self:updateButtons()
        end})
    end
    table.insert(buttons, {inputAction = InputAction.MENU_PAGE_PREV, text = g_i18n:getText("ui_ingameMenuPrev"), callback = function()
        g_shopMenu:onPagePrevious()
    end})
    table.insert(buttons, {inputAction = InputAction.MENU_PAGE_NEXT, text = g_i18n:getText("ui_ingameMenuNext"), callback = function()
        g_shopMenu:onPageNext()
    end})
    self:setMenuButtonInfo(buttons)
    self:setMenuButtonInfoDirty()
end

function OfficeWorkshopTab:openWorkshop()
    self.isPending = false
    local ok, message = pcall(function()
        local farmId = g_currentMission:getFarmId()
        local site = self.sites[self.index]
        if site == nil then
            PlaceableOfficeWorkshop.openWorkshop(farmId)
            return
        end
        local own, dialog = getDamageSystem()
        if own.canManageSite(site.building, site.point, farmId) then
            dialog.showManagement(site.building, site.point, farmId)
        else
            self:refreshSites()   -- sold or changed since the tab was opened
        end
    end)
    if not ok then
        Logging.warning("TheContractorOffice: could not open the workshop from the shop menu: %s", tostring(message))
        if self.siteLabel ~= nil then
            self.siteLabel:setText("Unable to open the workshop. See log.txt")
        end
    end
end

function OfficeWorkshopTab:onFrameOpen()
    OfficeWorkshopTab:superClass().onFrameOpen(self)
    self.index = 1
    local ok, message = pcall(self.refreshSites, self)
    if not ok then
        Logging.warning("TheContractorOffice: could not look up the farm's workshops: %s", tostring(message))
        self.sites = {}
    end
    -- A single workshop opens by itself. The game's own screen leaves the shop
    -- menu, so that one waits for the button and the tab can be paged past.
    self.isPending = ok and #self.sites == 1
end

function OfficeWorkshopTab:onFrameClose()
    self.isPending = false
    OfficeWorkshopTab:superClass().onFrameClose(self)
end

function OfficeWorkshopTab:update(dt)
    OfficeWorkshopTab:superClass().update(self, dt)
    -- Let the shop finish changing tabs before a dialog opens.
    if self.isPending and g_gui.currentGui ~= nil and g_gui.currentGui.target == g_shopMenu then
        self:openWorkshop()
    end
end

function OfficeWorkshopTab.install(shop)
    local key, directory = OfficeWorkshopTab.KEY, OfficeWorkshopTab.DIRECTORY
    local ads = FS25_AdvancedDamageSystem
    local frame = ads ~= nil and ads.ADS_InGameMenuFrame or nil
    local hasIcon = frame ~= nil and frame.MOD_DIR ~= nil
    local layout = hasIcon and "gui/workshopTabDamageSystem.xml" or "gui/workshopTab.xml"
    -- Newer versions of Advanced Damage System no longer have this picture: use our own then.
    local icon = hasIcon and frame.MOD_DIR .. "images/icons/workshop/workshop_manage.dds" or nil
    if icon == nil or not fileExists(icon) then
        icon = directory .. "gui/workshopTab.dds"
    end

    local page = OfficeWorkshopTab.new()
    g_gui:loadGui(directory .. layout, "officeWorkshopTabFrame", page, false)
    shop.controlIDs[key] = nil
    shop[key] = page
    shop.pagingElement:addElement(page)
    shop:exposeControlsAsFields(key)
    shop.pagingElement:updateAbsolutePosition()
    shop.pagingElement:updatePageMapping()
    shop:registerPage(page, nil, function()
        return true
    end)
    shop:addPageTab(page, icon, GuiUtils.getUVs({0, 0, 1024, 1024}))
    shop:rebuildTabList()
    page:initialize()
end

local listener = {isDone = false, waited = 0}

function listener:update(dt)
    if self.isDone or g_shopMenu == nil then
        return
    end
    if FS25_AdvancedDamageSystem ~= nil and g_shopMenu.pageADSFleet == nil and self.waited < OfficeWorkshopTab.WAIT then
        self.waited = self.waited + dt
        return
    end
    self.isDone = true
    if g_shopMenu[OfficeWorkshopTab.KEY] == nil then
        local ok, message = pcall(OfficeWorkshopTab.install, g_shopMenu)
        if not ok then
            Logging.warning("TheContractorOffice: could not add the workshop tab to the shop menu: %s", tostring(message))
        end
    end
end

function listener:deleteMap()
    self.isDone = false
    self.waited = 0
end

addModEventListener(listener)
