-- Shelving for the supplies of Advanced Damage System: parts boxes, filters, cans, batteries,
-- grease, small drum pallets. The prompt in front of it moves the farm's loose supplies nearby
-- onto free places. They stay the same objects, so ADS goes on counting them, and a player can
-- take each one off by hand. All moving is done by the server.
PlaceableOfficeShelf = {}
PlaceableOfficeShelf.REACH = 12      -- m around the shelf in which supplies are looked for
PlaceableOfficeShelf.GAP = 0.03      -- m kept free between two things
PlaceableOfficeShelf.STEP = 0.05     -- m between two places that are tried
PlaceableOfficeShelf.KINDS = {       -- the kinds of things in ADS that belong on a shelf
    adsSparePartsBox = true, adsCanister = true, adsConsumablePack = true, adsGreaseBox = true,
    adsChainOilBox = true, adsChainOilItem = true, adsBarrelPallet = true, adsOutletBox = true,
    adsThermometerBox = true, adsElectricityMeterBox = true
}
PlaceableOfficeShelf.shelves = {}

local ShelfActivatable = {}
local ShelfActivatable_mt = Class(ShelfActivatable)

function PlaceableOfficeShelf.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeShelf.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeShelf"
    schema:register(XMLValueType.NODE_INDEX, key .. "#triggerNode", "Where the player gets the prompt")
    schema:register(XMLValueType.FLOAT, key .. "#width", "Free width of a board in m")
    schema:register(XMLValueType.FLOAT, key .. "#depth", "Free depth of a board in m")
    schema:register(XMLValueType.FLOAT, key .. ".board(?)#y", "Height of the top of a board in m")
    schema:register(XMLValueType.FLOAT, key .. ".board(?)#height", "Free height above it in m")
end

function PlaceableOfficeShelf.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "officeShelfTriggerCallback", PlaceableOfficeShelf.officeShelfTriggerCallback)
    SpecializationUtil.registerFunction(placeableType, "storeOnOfficeShelf", PlaceableOfficeShelf.storeOnOfficeShelf)
end

function PlaceableOfficeShelf.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeShelf)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeShelf)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeShelf)
end

function PlaceableOfficeShelf:onLoad(savegame)
    local shelf = { boards = {} }
    shelf.width = self.xmlFile:getValue("placeable.officeShelf#width", 2.4)
    shelf.depth = self.xmlFile:getValue("placeable.officeShelf#depth", 0.9)
    self.xmlFile:iterate("placeable.officeShelf.board", function(_, key)
        table.insert(shelf.boards, { y = self.xmlFile:getValue(key .. "#y", 0), height = self.xmlFile:getValue(key .. "#height", 0.5) })
    end)
    self.officeShelf = shelf
    if self.isClient then
        shelf.activatable = ShelfActivatable.new(self)
        shelf.trigger = self.xmlFile:getValue("placeable.officeShelf#triggerNode", nil, self.components, self.i3dMappings)
        if shelf.trigger ~= nil then
            addTrigger(shelf.trigger, "officeShelfTriggerCallback", self)
        end
    end
end

-- Only a shelf that stands in the world counts, not the one shown while choosing a place.
function PlaceableOfficeShelf:onFinalizePlacement()
    PlaceableOfficeShelf.shelves[self] = true
end

function PlaceableOfficeShelf:onDelete()
    PlaceableOfficeShelf.shelves[self] = nil
    local shelf = self.officeShelf
    if shelf == nil then
        return
    end
    if shelf.activatable ~= nil then
        g_currentMission.activatableObjectsSystem:removeActivatable(shelf.activatable)
    end
    if shelf.trigger ~= nil then
        removeTrigger(shelf.trigger)
        shelf.trigger = nil
    end
end

function PlaceableOfficeShelf:officeShelfTriggerCallback(triggerId, otherId, onEnter, onLeave, onStay)
    if (onEnter or onLeave) and g_localPlayer ~= nil and otherId == g_localPlayer.rootNode then
        if onEnter then
            g_currentMission.activatableObjectsSystem:addActivatable(self.officeShelf.activatable)
        else
            g_currentMission.activatableObjectsSystem:removeActivatable(self.officeShelf.activatable)
        end
    end
end

-- Whether this is a supply of ADS that belongs on a shelf.
function PlaceableOfficeShelf.getIsSupply(vehicle)
    if vehicle == nil or vehicle.isDeleted or vehicle.isDeleting or vehicle.markedForDeletion or vehicle.rootNode == nil then
        return false
    end
    local kind = string.match(vehicle.typeName or "", "([^%.]+)$")
    if kind ~= nil and PlaceableOfficeShelf.KINDS[kind] then
        return true
    end
    return string.find(vehicle.configFileName or "", "greaseCartridge/greaseCartridge.xml", 1, true) ~= nil
end

-- Whether nobody carries it, and it is not fixed to a vehicle, kept in a tool box or in use.
function PlaceableOfficeShelf.getIsLoose(vehicle)
    if vehicle.isAddedToPhysics == false or vehicle.dynamicMountObject ~= nil or vehicle.tensionMountObject ~= nil then
        return false
    end
    local ads = FS25_AdvancedDamageSystem
    if ads ~= nil then
        local cans, inventory = ads.ADS_Canisters, ads.ADS_Inventory
        if cans ~= nil and cans.isParked ~= nil and cans.isParked(vehicle) then
            return false
        end
        if inventory ~= nil and inventory.getLocationInfo ~= nil and inventory.LOCATION ~= nil and inventory.LOCATION.GROUND ~= nil then
            local info = inventory.getLocationInfo(vehicle)
            if info ~= nil and info.location ~= inventory.LOCATION.GROUND then
                return false
            end
        end
    end
    return true
end

-- Where the thing is, seen from the shelf: left to right, up, back to front, and its turn.
local function getPose(placeable, vehicle)
    local wx, wy, wz = getWorldTranslation(vehicle.rootNode)
    local x, y, z = worldToLocal(placeable.rootNode, wx, wy, wz)
    local dx, _, dz = localDirectionToWorld(vehicle.rootNode, 0, 0, 1)
    local lx, _, lz = worldDirectionToLocal(placeable.rootNode, dx, 0, dz)
    return x, y, z, math.atan2(lx, lz)
end

local function isOnShelf(placeable, x, y, z)
    local shelf = placeable.officeShelf
    local top = shelf.boards[#shelf.boards]
    return math.abs(x) <= shelf.width * 0.5 + 0.1 and math.abs(z) <= shelf.depth * 0.5 + 0.1 and y > -0.05 and top ~= nil and y < top.y + top.height + 0.1
end

local function getSize(vehicle)
    local size = vehicle.size or {}
    return size.width or 0.5, size.length or 0.5, size.height or 0.5
end

-- The board a thing at this height stands on.
local function getBoard(shelf, y)
    local best
    for i, board in ipairs(shelf.boards) do
        if y > board.y - 0.1 then
            best = i
        end
    end
    return best or 1
end

-- A free place for a thing of this size, or nil. taken: for each board, the boxes on it.
function PlaceableOfficeShelf.findPlace(shelf, taken, width, length, height)
    local gap, step = PlaceableOfficeShelf.GAP, PlaceableOfficeShelf.STEP
    local order = {}
    for i, board in ipairs(shelf.boards) do
        if height + gap <= board.height then
            table.insert(order, i)
        end
    end
    -- heavy, tall things only fit low down; the rest goes where it fits most closely
    table.sort(order, function(a, b)
        return shelf.boards[a].height < shelf.boards[b].height or (shelf.boards[a].height == shelf.boards[b].height and a < b)
    end)
    for _, i in ipairs(order) do
        for _, turned in ipairs({ false, true }) do
            local w, l = width, length
            if turned then
                w, l = length, width
            end
            local freeX, freeZ = (shelf.width - w) * 0.5, (shelf.depth - l) * 0.5
            if freeX >= -0.001 and freeZ >= -0.001 then
                -- the back row first, from the left
                for nz = 0, math.floor(2 * freeZ / step + 0.001) do
                    local z = -freeZ + nz * step
                    for nx = 0, math.floor(2 * freeX / step + 0.001) do
                        local x = -freeX + nx * step
                        local free = true
                        for _, box in ipairs(taken[i]) do
                            if math.abs(x - box.x) < (w + box.w) * 0.5 + gap and math.abs(z - box.z) < (l + box.l) * 0.5 + gap then
                                free = false
                                break
                            end
                        end
                        if free then
                            return i, x, z, turned, w, l
                        end
                    end
                end
            end
        end
    end
    return nil
end

local function moveTo(placeable, vehicle, x, y, z, turned)
    local wx, wy, wz = localToWorld(placeable.rootNode, x, y, z)
    local dx, _, dz = localDirectionToWorld(placeable.rootNode, turned and 1 or 0, 0, turned and 0 or 1)
    vehicle:removeFromPhysics()
    vehicle:setAbsolutePosition(wx, wy, wz, 0, MathUtil.getYRotationFromDirection(dx, dz), 0)
    vehicle:addToPhysics()
    for _, component in ipairs(vehicle.components) do
        setLinearVelocity(component.node, 0, 0, 0)
        setAngularVelocity(component.node, 0, 0, 0)
    end
    vehicle:raiseActive()
    if vehicle.vehicleDirtyFlag ~= nil then
        vehicle:raiseDirtyFlags(vehicle.vehicleDirtyFlag)
    end
end

-- Moves the loose supplies nearby onto the shelf. Gives how many were moved, and how many found no room.
function PlaceableOfficeShelf:storeOnOfficeShelf()
    local shelf, farmId = self.officeShelf, self:getOwnerFarmId()
    local loose, taken = {}, {}
    for i = 1, #shelf.boards do
        taken[i] = {}
    end
    for _, vehicle in ipairs(g_currentMission.vehicleSystem.vehicles) do
        -- ground things of other mods can stand on the shelf too, so everything small on it takes up room
        if vehicle.rootNode ~= nil and not vehicle.isDeleted then
            local x, y, z, turn = getPose(self, vehicle)
            if isOnShelf(self, x, y, z) then
                local width, length = getSize(vehicle)
                local c, s = math.abs(math.cos(turn)), math.abs(math.sin(turn))
                table.insert(taken[getBoard(shelf, y)], { x = x, z = z, w = width * c + length * s, l = width * s + length * c })
            elseif math.sqrt(x * x + z * z) <= PlaceableOfficeShelf.REACH and math.abs(y) < 3
                and PlaceableOfficeShelf.getIsSupply(vehicle) and vehicle:getOwnerFarmId() == farmId and PlaceableOfficeShelf.getIsLoose(vehicle) then
                local elsewhere = false
                for other in pairs(PlaceableOfficeShelf.shelves) do
                    if other ~= self and isOnShelf(other, getPose(other, vehicle)) then
                        elsewhere = true
                        break
                    end
                end
                if not elsewhere then
                    local width, length, height = getSize(vehicle)
                    table.insert(loose, { vehicle = vehicle, width = width, length = length, height = height, volume = width * length * height, far = x * x + z * z })
                end
            end
        end
    end
    table.sort(loose, function(a, b)
        return a.volume > b.volume or (a.volume == b.volume and a.far < b.far)
    end)
    local moved, left = 0, 0
    for _, thing in ipairs(loose) do
        local i, x, z, turned, w, l = PlaceableOfficeShelf.findPlace(shelf, taken, thing.width, thing.length, thing.height)
        if i ~= nil then
            table.insert(taken[i], { x = x, z = z, w = w, l = l })
            moveTo(self, thing.vehicle, x, shelf.boards[i].y + 0.01, z, turned)
            moved = moved + 1
        else
            left = left + 1
        end
    end
    return moved, left
end

function PlaceableOfficeShelf.showResult(moved, left)
    local text
    if moved == 0 and left == 0 then
        text = string.format("No loose ADS supplies within %d m of this shelf", PlaceableOfficeShelf.REACH)
    elseif left == 0 then
        text = string.format("%d put on the shelf", moved)
    else
        text = string.format("%d put on the shelf, no room for %d", moved, left)
    end
    g_currentMission:addIngameNotification(left > 0 and FSBaseMission.INGAME_NOTIFICATION_INFO or FSBaseMission.INGAME_NOTIFICATION_OK, text)
end

function ShelfActivatable.new(placeable)
    local self = setmetatable({}, ShelfActivatable_mt)
    self.placeable = placeable
    self.activateText = "Put ADS supplies on the shelf"
    return self
end

function ShelfActivatable:getIsActivatable()
    return self.placeable:getOwnerFarmId() == g_currentMission:getFarmId() and not g_localPlayer:getIsInVehicle()
end

function ShelfActivatable:getDistance(x, y, z)
    local tx, ty, tz = getWorldTranslation(self.placeable.officeShelf.trigger)
    return MathUtil.vector3Length(x - tx, y - ty, z - tz)
end

function ShelfActivatable:run()
    if g_server ~= nil then
        PlaceableOfficeShelf.showResult(self.placeable:storeOnOfficeShelf())
    else
        g_client:getServerConnection():sendEvent(OfficeShelfEvent.new(self.placeable))
    end
end

-- In multiplayer a player asks the server, and the server answers with the two numbers.
OfficeShelfEvent = {}
local OfficeShelfEvent_mt = Class(OfficeShelfEvent, Event)
InitEventClass(OfficeShelfEvent, "OfficeShelfEvent")

function OfficeShelfEvent.emptyNew()
    return Event.new(OfficeShelfEvent_mt)
end

function OfficeShelfEvent.new(placeable, moved, left)
    local self = OfficeShelfEvent.emptyNew()
    self.placeable = placeable
    self.moved, self.left = moved or 0, left or 0
    return self
end

function OfficeShelfEvent:writeStream(streamId, connection)
    NetworkUtil.writeNodeObject(streamId, self.placeable)
    streamWriteUInt16(streamId, self.moved)
    streamWriteUInt16(streamId, self.left)
end

function OfficeShelfEvent:readStream(streamId, connection)
    self.placeable = NetworkUtil.readNodeObject(streamId)
    self.moved = streamReadUInt16(streamId)
    self.left = streamReadUInt16(streamId)
    self:run(connection)
end

function OfficeShelfEvent:run(connection)
    if connection:getIsServer() then
        PlaceableOfficeShelf.showResult(self.moved, self.left)
        return
    end
    local placeable = self.placeable
    local player = g_currentMission.playerSystem:getPlayerByConnection(connection)
    if placeable ~= nil and placeable.storeOnOfficeShelf ~= nil and player ~= nil and player.farmId == placeable:getOwnerFarmId() then
        connection:sendEvent(OfficeShelfEvent.new(placeable, placeable:storeOnOfficeShelf()))
    end
end
