-- The certificates wall: one frame for everything the farm's permanent staff in
-- The Contractor (by Ozz) are certified in. That is their certificates, their
-- trades in the workshop, and the kinds of field work they are rated 9 or 10 in.
-- Frames without one show their green mount. More than fit take turns.
-- Every player's game has The Contractor's lists, so nothing is saved or sent.
-- The letters are those of the plaques (PlaceableOfficeAward).
PlaceableOfficeCertificates = {}
PlaceableOfficeCertificates.UPDATE_MS = 5000
PlaceableOfficeCertificates.PAGE_MS = 45000
PlaceableOfficeCertificates.TEXT_DISTANCE = 15   -- metres
PlaceableOfficeCertificates.EXPERT = 9           -- the rating from which field work counts
PlaceableOfficeCertificates.COURSES = { spraying = "Safe Spraying" }
PlaceableOfficeCertificates.TRADES = { mechanic = "Machinery Mechanics", diagnostician = "Vehicle Electrics", bodyworker = "Body Repair", storekeeper = "Stores Management" }
PlaceableOfficeCertificates.SKILLS = { harvesting = "Advanced Harvesting", baling = "Advanced Baling", grassland = "Advanced Grassland Work", tillage = "Advanced Tillage",
    seeding = "Advanced Seeding", planting = "Advanced Planting", cropCare = "Advanced Crop Care", haulage = "Advanced Haulage" }
PlaceableOfficeCertificates.reported = {}

function PlaceableOfficeCertificates.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeCertificates.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeCertificates"
    schema:register(XMLValueType.NODE_INDEX, key .. "#root", "Node the letters are placed under")
    schema:register(XMLValueType.NODE_INDEX, key .. "#dark", "The names take its material")
    schema:register(XMLValueType.NODE_INDEX, key .. "#green", "The subjects take its material")
    schema:register(XMLValueType.STRING, key .. ".frame(?)#translation", "Middle of the frame, x y z in metres")
    schema:register(XMLValueType.NODE_INDEX, key .. ".frame(?)#paper", "The certificate in it")
end

function PlaceableOfficeCertificates.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeCertificates", PlaceableOfficeCertificates.updateOfficeCertificates)
end

function PlaceableOfficeCertificates.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeCertificates)
    SpecializationUtil.registerEventListener(placeableType, "onUpdate", PlaceableOfficeCertificates)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeCertificates)
end

local function numbers(text)
    local values = {}
    for value in string.gmatch(text or "", "%S+") do
        table.insert(values, tonumber(value))
    end
    return values[1] or 0, values[2] or 0, values[3] or 0
end

-- Reading The Contractor's staff ------------------------------------------------

local function readCertificates(farmId)
    local mod, contractor = FS25_TheContractor, g_currentMission.TheContractor
    local workers = contractor.Staff:getPermanentRoster(farmId)
    table.sort(workers, function(a, b)
        return (a.id or 0) < (b.id or 0)
    end)
    local courses, trades, skills = {}, {}, {}
    for _, worker in ipairs(workers) do
        local name = tostring(worker.name or "")
        for _, course in ipairs(mod.TheContractorTraining ~= nil and mod.TheContractorTraining.CERTIFICATION_KEYS or {}) do
            if worker:hasCertification(course) then
                table.insert(courses, { name = name, subject = PlaceableOfficeCertificates.COURSES[course] or tostring(course) })
            end
        end
        for _, trade in ipairs(mod.TheContractorWorkshop ~= nil and mod.TheContractorWorkshop.getSkillList(worker) or {}) do
            table.insert(trades, { name = name, subject = string.format("%s, level %d", PlaceableOfficeCertificates.TRADES[trade.role] or tostring(trade.role), trade.level or 1) })
        end
        for _, item in ipairs(worker:getSkillsByRating()) do
            if (item.rating or 0) >= PlaceableOfficeCertificates.EXPERT then
                table.insert(skills, { name = name, subject = PlaceableOfficeCertificates.SKILLS[item.skill] or tostring(item.skill) })
            end
        end
    end
    -- the ones they went on a course for come first
    for _, list in ipairs({ trades, skills }) do
        for _, item in ipairs(list) do
            table.insert(courses, item)
        end
    end
    return courses
end

function PlaceableOfficeCertificates.getCertificates(farmId)
    if FS25_TheContractor == nil or g_currentMission.TheContractor == nil or g_currentMission.TheContractor.Staff == nil or farmId == nil or farmId == 0 then
        return {}
    end
    local ok, result = pcall(readCertificates, farmId)
    if ok then
        return result
    end
    result = tostring(result)
    if not PlaceableOfficeCertificates.reported[result] then
        PlaceableOfficeCertificates.reported[result] = true
        Logging.warning("TheContractorOffice: certificates: %s", result)
    end
    return {}
end

-- The placeable ---------------------------------------------------------------

function PlaceableOfficeCertificates:onLoad(savegame)
    if not self.isClient then
        return
    end
    local node = function(key)
        return self.xmlFile:getValue("placeable.officeCertificates" .. key, nil, self.components, self.i3dMappings)
    end
    local parent = node("#root")
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(PlaceableOfficeAward.OVERLAY, self.baseDirectory), false, false)
    if parent == nil or overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the letters for the certificates")
        return
    end
    local wall = { overlay = overlay, requestId = requestId, frames = {}, page = 0, pageMs = 0, wait = 300 + math.random(0, 700), inks = {} }
    for _, name in ipairs({ "dark", "green" }) do
        local ink = node("#" .. name)
        wall.inks[name] = ink ~= nil and getMaterial(ink, 0) or nil
    end
    self.xmlFile:iterate("placeable.officeCertificates.frame", function(_, key)
        local frame = { nodes = {}, paper = self.xmlFile:getValue(key .. "#paper", nil, self.components, self.i3dMappings), root = createTransformGroup("certificate") }
        if frame.paper ~= nil then
            setVisibility(frame.paper, false)
        end
        link(parent, frame.root)
        setTranslation(frame.root, numbers(self.xmlFile:getValue(key .. "#translation")))
        table.insert(wall.frames, frame)
    end)
    self.officeCertificates = wall
end

function PlaceableOfficeCertificates:onDelete()
    local wall = self.officeCertificates
    if wall == nil then
        return
    end
    self.officeCertificates = nil
    delete(wall.overlay)
    g_i3DManager:releaseSharedI3DFile(wall.requestId)
end

function PlaceableOfficeCertificates:onUpdate(dt)
    local wall = self.officeCertificates
    if wall == nil or #wall.frames == 0 then
        return
    end
    self:raiseActive()
    wall.pageMs = wall.pageMs + dt
    wall.wait = wall.wait - dt
    if wall.wait > 0 then
        return
    end
    wall.wait = 1000
    local camera = g_cameraManager ~= nil and g_cameraManager:getActiveCamera() or nil
    if camera == nil or camera == 0 then
        return
    end
    local x, y, z = getWorldTranslation(wall.frames[1].root)
    local cx, cy, cz = getWorldTranslation(camera)
    if (x - cx) ^ 2 + (y - cy) ^ 2 + (z - cz) ^ 2 < PlaceableOfficeCertificates.TEXT_DISTANCE ^ 2 then
        wall.wait = PlaceableOfficeCertificates.UPDATE_MS
        self:updateOfficeCertificates()
    end
end

-- One line, its middle at x = 0. size is the height of a capital, in metres.
local function write(wall, frame, text, y, size, room, ink)
    local shapes, index = getChildAt(wall.overlay, 0), PlaceableOfficeAward.getLetterIndex()
    local line, width = {}, 0
    for letter in string.gmatch(text, "[%z\1-\127\194-\244][\128-\191]*") do
        local i = index[letter]
        if i ~= nil then
            table.insert(line, { i - 1, width })
        end
        width = width + (i ~= nil and PlaceableOfficeAward.LETTERS[i][2] or PlaceableOfficeAward.SPACE)
    end
    if #line == 0 then
        return
    end
    size = math.min(size, room / width)
    for _, item in ipairs(line) do
        local node = clone(getChildAt(shapes, item[1]), false, false, false)
        link(frame.root, node)
        setVisibility(node, true)
        setTranslation(node, (item[2] - width / 2) * size, y - size / 2, 0.0018)
        setScale(node, size, size, 1)
        if wall.inks[ink] ~= nil then
            setMaterial(node, wall.inks[ink], 0)
        end
        table.insert(frame.nodes, node)
    end
end

function PlaceableOfficeCertificates:updateOfficeCertificates()
    local wall = self.officeCertificates
    local farmId = self:getOwnerFarmId()
    if self.propertyState == PlaceablePropertyState.CONSTRUCTION_PREVIEW or farmId == nil or farmId == 0 then
        farmId = g_currentMission:getFarmId()
    end
    local list = PlaceableOfficeCertificates.getCertificates(farmId)
    if wall.pageMs >= PlaceableOfficeCertificates.PAGE_MS then
        wall.pageMs = 0
        wall.page = wall.page + 1
    end
    wall.page = wall.page % math.max(math.ceil(#list / #wall.frames), 1)
    for i, frame in ipairs(wall.frames) do
        local item = list[wall.page * #wall.frames + i]
        local signature = item ~= nil and item.name .. "|" .. item.subject or ""
        if signature ~= frame.signature then
            frame.signature = signature
            for _, node in ipairs(frame.nodes) do
                delete(node)
            end
            frame.nodes = {}
            if frame.paper ~= nil then
                setVisibility(frame.paper, item ~= nil)
            end
            if item ~= nil then
                write(wall, frame, item.name, 0.0145, 0.0185, 0.25, "dark")
                write(wall, frame, item.subject, -0.0365, 0.0150, 0.27, "green")
            end
        end
    end
end
