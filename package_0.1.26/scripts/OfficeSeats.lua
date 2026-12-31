-- Which of our sofas and chairs The Contractor's staff may sit on: all of them, only
-- the ones the player chose, or none. The choice is an option on the game's settings
-- page. With "only the ones I choose", a key next to a seat switches that one.
-- The choice is kept with every seat in the savegame (see PlaceableOfficeSeat) and
-- travels to joining players the same way. The Contractor's own seats are left alone,
-- and without The Contractor there is no option and no prompt.
OfficeSeats = {}
OfficeSeats.ALL, OfficeSeats.CHOSEN, OfficeSeats.NONE = 1, 2, 3
OfficeSeats.TEXTS = { "All seats", "Only the ones I choose", "None" }
OfficeSeats.HEADER = "The Contractors Furniture"
OfficeSeats.TITLE = "Staff sit on our sofas and chairs"
OfficeSeats.TOOLTIP = "Which sofas and chairs from The Contractors Furniture your staff may use. With 'Only the ones I choose', walk up to a seat to switch it on or off. A change shows once you look away."
OfficeSeats.REACH = 1.6      -- metres from the player to a place to sit
OfficeSeats.HEIGHT = 2       -- metres, so that a seat on another floor doesn't count
OfficeSeats.CHECK_MS = 200

-- ---------- the choice ----------

function OfficeSeats.getMode()
    return g_currentMission ~= nil and g_currentMission.officeSeatsMode or OfficeSeats.ALL
end

-- On this machine only.
function OfficeSeats.applyMode(mode)
    if g_currentMission == nil or OfficeSeats.TEXTS[mode] == nil then
        return
    end
    g_currentMission.officeSeatsMode = mode
    local system = g_currentMission.placeableSystem
    for _, placeable in ipairs(system ~= nil and system.placeables or {}) do
        if placeable.officeSeats ~= nil then
            PlaceableOfficeSeat.showState(placeable)
        end
    end
    OfficeSeats.refreshOption()
end

function OfficeSeats.canChange()
    return g_currentMission:getIsServer() or g_currentMission.isMasterUser == true
end

function OfficeSeats.setMode(mode)
    if not OfficeSeats.canChange() or OfficeSeats.TEXTS[mode] == nil then
        return
    end
    OfficeSeats.applyMode(mode)
    if g_server ~= nil then
        g_server:broadcastEvent(OfficeSeatsEvent.new(mode))
    else
        g_client:getServerConnection():sendEvent(OfficeSeatsEvent.new(mode))
    end
end

OfficeSeatsEvent = {}
local OfficeSeatsEvent_mt = Class(OfficeSeatsEvent, Event)
InitEventClass(OfficeSeatsEvent, "OfficeSeatsEvent")

function OfficeSeatsEvent.emptyNew()
    return Event.new(OfficeSeatsEvent_mt)
end

function OfficeSeatsEvent.new(mode)
    local self = OfficeSeatsEvent.emptyNew()
    self.mode = mode
    return self
end

function OfficeSeatsEvent:writeStream(streamId, connection)
    streamWriteUInt8(streamId, self.mode)
end

function OfficeSeatsEvent:readStream(streamId, connection)
    self.mode = streamReadUInt8(streamId)
    self:run(connection)
end

-- On the server only the host or an admin may change it. Anyone else gets the
-- server's own choice back.
function OfficeSeatsEvent:run(connection)
    if connection:getIsServer() then
        OfficeSeats.applyMode(self.mode)
    elseif connection:getIsLocal() or g_currentMission.userManager:getIsConnectionMasterUser(connection) then
        OfficeSeats.applyMode(self.mode)
        g_server:broadcastEvent(OfficeSeatsEvent.new(OfficeSeats.getMode()), false, connection)
    else
        connection:sendEvent(OfficeSeatsEvent.new(OfficeSeats.getMode()))
    end
end

-- ---------- the option on the settings page ----------

OfficeSeats.controls = {}      -- what the focus manager has to know about
local target = {}              -- its name has to be the page's

function target.onSeatsChanged(_, state)
    OfficeSeats.setMode(state)
    OfficeSeats.refreshOption()
end

local function getPage()
    local menu = g_gui ~= nil and g_gui.screenControllers ~= nil and g_gui.screenControllers[InGameMenu] or nil
    return menu ~= nil and menu.pageSettings or nil
end

-- A copy must not share its focus ids with the original.
local function newFocusIds(element)
    element.focusId = FocusManager:serveAutoFocusId()
    for _, child in pairs(element.elements or {}) do
        newFocusIds(child)
    end
end

function OfficeSeats.removeOption(page)
    for _, element in ipairs(page.officeSeatsElements or {}) do
        if element.parent ~= nil then
            element.parent:removeElement(element)
        end
        element:delete()
    end
    page.officeSeatsElements = nil
    OfficeSeats.controls, OfficeSeats.option = {}, nil
end

function OfficeSeats.addOption(page)
    local layout = page.gameSettingsLayout
    OfficeSeats.removeOption(page)
    page.officeSeatsElements = {}
    target.name = page.name
    for _, element in ipairs(layout.elements) do
        if element.name == "sectionHeader" then
            local header = element:clone(layout)
            table.insert(page.officeSeatsElements, header)
            header:setText(OfficeSeats.HEADER)
            newFocusIds(header)
            table.insert(OfficeSeats.controls, header)
            break
        end
    end
    -- a row of the game's own with a choice of several
    local row = page.multiVolumeVoiceBox:clone(layout)
    table.insert(page.officeSeatsElements, row)
    row.id = "officeSeatsBox"
    local option, title = row.elements[1], row.elements[2]
    option.id = "officeSeats"
    option.target = target
    option:setCallback("onClickCallback", "onSeatsChanged")
    option.elements[1]:setText(OfficeSeats.TOOLTIP)
    title:setText(OfficeSeats.TITLE)
    option:setTexts({ unpack(OfficeSeats.TEXTS) })
    newFocusIds(row)
    table.insert(OfficeSeats.controls, option)
    OfficeSeats.option = option
    OfficeSeats.refreshOption()
    layout:invalidateLayout()
end

function OfficeSeats.refreshOption()
    local option = OfficeSeats.option
    if option ~= nil and g_currentMission ~= nil then
        option:setState(OfficeSeats.getMode())
        option:setDisabled(not OfficeSeats.canChange())
    end
end

function OfficeSeats.onFocusPage(gui)
    if gui ~= "ingameMenuSettings" or OfficeSeats.option == nil then
        return
    end
    for _, control in ipairs(OfficeSeats.controls) do
        if FocusManager.currentFocusData.idToElementMapping[control.focusId] == nil then
            FocusManager:loadElementFromCustomValues(control, nil, nil, false, false)
        end
    end
    local page = getPage()
    if page ~= nil then
        page.gameSettingsLayout:invalidateLayout()
    end
end

function OfficeSeats.installHooks()
    if not InGameMenuSettingsFrame.officeSeatsHooked then
        InGameMenuSettingsFrame.officeSeatsHooked = true
        InGameMenuSettingsFrame.onFrameOpen = Utils.appendedFunction(InGameMenuSettingsFrame.onFrameOpen, function()
            OfficeSeats.refreshOption()
        end)
    end
    if not FocusManager.officeSeatsHooked then
        FocusManager.officeSeatsHooked = true
        FocusManager.setGui = Utils.appendedFunction(FocusManager.setGui, function(_, gui)
            OfficeSeats.onFocusPage(gui)
        end)
    end
end

-- ---------- the key next to a seat ----------

local prompt = { wait = 0 }
OfficeSeats.prompt = prompt

function prompt.getText(placeable)
    return placeable.officeSeats.isChosen and "Stop staff sitting here" or "Let staff sit here"
end

-- The player's own seat nearest to them, or nil.
function prompt.find()
    local player = g_localPlayer
    local system = g_currentMission ~= nil and g_currentMission.placeableSystem or nil
    if OfficeSeats.getMode() ~= OfficeSeats.CHOSEN or system == nil or player == nil or player.rootNode == nil or player:getIsInVehicle() then
        return nil
    end
    local px, py, pz = getWorldTranslation(player.rootNode)
    local farmId = g_currentMission:getFarmId()
    local best, bestDistance = nil, OfficeSeats.REACH
    for _, placeable in ipairs(system.placeables) do
        local data = placeable.officeSeats
        -- only a placed seat has a spot, and only with The Contractor
        if data ~= nil and data.spot ~= nil and not placeable.isDeleted and not placeable.markedForDeletion and placeable:getOwnerFarmId() == farmId then
            for _, node in ipairs(data.nodes) do
                local x, y, z = getWorldTranslation(node)
                local distance = MathUtil.vector2Length(px - x, pz - z)
                if distance < bestDistance and math.abs(py - y) < OfficeSeats.HEIGHT then
                    best, bestDistance = placeable, distance
                end
            end
        end
    end
    return best
end

function prompt.show()
    local text = prompt.placeable ~= nil and prompt.getText(prompt.placeable) or nil
    if prompt.eventId == nil or text == prompt.text then
        return
    end
    prompt.text = text
    if text ~= nil then
        g_inputBinding:setActionEventText(prompt.eventId, text)
    end
    g_inputBinding:setActionEventTextVisibility(prompt.eventId, text ~= nil)
end

function prompt.press()
    local placeable = prompt.find()
    if placeable == nil or g_gui:getIsGuiVisible() then
        return
    end
    placeable:setOfficeSwitch(not placeable.officeSeats.isChosen)
    prompt.placeable = placeable
    prompt.show()
end

-- The game makes the player's keys anew now and then, on foot without a context.
function prompt.register(context)
    local registering = g_inputBinding.registrationContext
    if InputAction.OFFICE_SEAT_CHOOSE == nil or context ~= nil or registering == nil or registering.name ~= PlayerInputComponent.INPUT_CONTEXT_NAME then
        return
    end
    local _, eventId = g_inputBinding:registerActionEvent(InputAction.OFFICE_SEAT_CHOOSE, prompt, prompt.press, false, true, false, true)
    prompt.eventId, prompt.text = eventId, nil
    if eventId ~= nil then
        g_inputBinding:setActionEventTextPriority(eventId, GS_PRIO_VERY_HIGH)
        g_inputBinding:setActionEventTextVisibility(eventId, false)
    end
end

if PlayerInputComponent ~= nil and not PlayerInputComponent.officeSeatsHooked then
    PlayerInputComponent.officeSeatsHooked = true
    PlayerInputComponent.registerGlobalPlayerActionEvents = Utils.appendedFunction(PlayerInputComponent.registerGlobalPlayerActionEvents, function(component, context)
        if component.player ~= nil and component.player.isOwner then
            OfficeSeats.prompt.register(context)
        end
    end)
end

-- ---------- with the map ----------

local listener = {}
OfficeSeats.listener = listener

function listener:update(dt)
    -- once, when everything is loaded: The Contractor may come after this mod
    if not self.isDone then
        self.isDone = true
        local page = getPage()
        if page ~= nil then
            if PlaceableOfficeSeat ~= nil and PlaceableOfficeSeat.getContractor() ~= nil then
                local ok, message = pcall(OfficeSeats.addOption, page)
                if ok then
                    OfficeSeats.installHooks()
                else
                    pcall(OfficeSeats.removeOption, page)
                    Logging.warning("The Contractors Furniture: could not add the staff seating option to the settings: %s", tostring(message))
                end
            else
                -- left from a savegame that had The Contractor
                OfficeSeats.removeOption(page)
            end
        end
    end
    prompt.wait = prompt.wait - dt
    if prompt.wait <= 0 then
        prompt.wait = OfficeSeats.CHECK_MS
        prompt.placeable = prompt.find()
        prompt.show()
    end
end

function listener:deleteMap()
    self.isDone = false
    prompt.eventId, prompt.text, prompt.placeable, prompt.wait = nil, nil, nil, 0
end

addModEventListener(listener)
