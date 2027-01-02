-- The staff cards on the sideboard: the farm's people in The Contractor (by
-- Ozz), each with a name, a photo, their three best skills, a star rating and
-- how well they handle small, medium and large tractors.
-- The photo is the game's own picture of the worker's face, the one its
-- wardrobe shows, on a flat window in the card. The hair and clothes in it are
-- the picture's. (Up to 0.1.16.0 it was the whole model at a smaller size, but
-- the game can't make a person smaller: the arms and hands go everywhere.)
-- A grey figure shows if there is nobody for the card or no picture.
-- Every player's game has The Contractor's lists, so nothing is saved or sent.
-- The letters are those of the plaques (PlaceableOfficeAward).
PlaceableOfficeTeam = {}
PlaceableOfficeTeam.UPDATE_MS = 3000
PlaceableOfficeTeam.PAGE_MS = 45000      -- how long a page shows when there are more people than cards
PlaceableOfficeTeam.TEXT_DISTANCE = 20   -- metres
PlaceableOfficeTeam.UNIT = 0.000488      -- a card is 1000 x 639 of these
PlaceableOfficeTeam.SKILLS = { harvesting = "Harvesting", baling = "Baling", grassland = "Grassland", tillage = "Tillage",
    seeding = "Seeding", planting = "Planting", cropCare = "Crop care", haulage = "Haulage" }
PlaceableOfficeTeam.reported = {}

function PlaceableOfficeTeam.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeTeam.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeTeam"
    schema:register(XMLValueType.NODE_INDEX, key .. "#root", "Node the cards are placed under")
    for _, name in ipairs({ "bar", "star", "light", "dark", "green" }) do
        schema:register(XMLValueType.NODE_INDEX, key .. "#" .. name, "A shape to copy, or whose material the letters take")
    end
    schema:register(XMLValueType.STRING, key .. ".card(?)#translation", "Middle of the card, x y z in metres")
    schema:register(XMLValueType.BOOL, key .. ".card(?)#photoRight", "The photo is on the right", false)
    schema:register(XMLValueType.NODE_INDEX, key .. ".card(?)#blank", "Covers the window while there is no photo")
    schema:register(XMLValueType.NODE_INDEX, key .. ".card(?)#photo", "Takes the picture of the person")
end

function PlaceableOfficeTeam.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeTeam", PlaceableOfficeTeam.updateOfficeTeam)
end

function PlaceableOfficeTeam.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeTeam)
    SpecializationUtil.registerEventListener(placeableType, "onUpdate", PlaceableOfficeTeam)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeTeam)
end

local function report(problem)
    problem = tostring(problem)
    if not PlaceableOfficeTeam.reported[problem] then
        PlaceableOfficeTeam.reported[problem] = true
        Logging.warning("TheContractorOffice: staff cards: %s", problem)
    end
end

local function numbers(text)
    local values = {}
    for value in string.gmatch(text or "", "%S+") do
        table.insert(values, tonumber(value))
    end
    return values[1] or 0, values[2] or 0, values[3] or 0
end

-- Reading The Contractor's staff ------------------------------------------------

local function getContractor()
    return FS25_TheContractor, g_currentMission ~= nil and g_currentMission.TheContractor or nil
end

-- One of The Contractor's own texts, or nil.
local function getText(mod, key)
    local modName = mod.TheContractor ~= nil and mod.TheContractor.modName or "FS25_TheContractor"
    for _, try in ipairs({ function() return mod.g_i18n:getText(key) end, function() return g_i18n:getText(key, modName) end }) do
        local ok, text = pcall(try)
        if ok and type(text) == "string" and text ~= "" and string.find(text, key, 1, true) == nil then
            return text
        end
    end
    return nil
end

local function readTeam(farmId)
    local mod, contractor = getContractor()
    local people = {}
    local workers = contractor.Staff:getPermanentRoster(farmId)
    table.sort(workers, function(a, b)
        return (a.id or 0) < (b.id or 0)
    end)
    for _, worker in ipairs(workers) do
        local person = { id = worker.id, source = worker, name = tostring(worker.name or ""), rows = {}, stars = 0 }
        person.role = worker.age ~= nil and string.format("Operator, age %d", worker.age) or "Operator"
        local total = 0
        for i, item in ipairs(worker:getSkillsByRating()) do
            if i <= 3 then
                local rating = math.floor((item.rating or 0) + 0.5)
                total = total + rating
                table.insert(person.rows, { getText(mod, "tc_skill_" .. item.skill) or PlaceableOfficeTeam.SKILLS[item.skill] or item.skill, rating, 10 })
            end
        end
        if #person.rows > 0 then
            person.stars = math.floor(total / #person.rows / 2 + 0.5)
        end
        local tiers = worker.tierCapability
        if tiers ~= nil and tiers.small ~= nil then
            person.note = string.format("S %d   M %d   L %d", tiers.small, tiers.medium or 0, tiers.large or 0)
        end
        table.insert(people, person)
    end
    -- the office staff have a level instead of skills
    local office = contractor.Office
    if office ~= nil and office.getMembers ~= nil then
        for _, member in ipairs(office:getMembers(farmId)) do
            local level = member.level or 1
            table.insert(people, { id = member.id, source = member, name = tostring(member.name or ""),
                role = getText(mod, "tc_office_role_" .. tostring(member.role)) or "Office", rows = { { "Level", level, 3 } }, stars = math.floor(level * 5 / 3 + 0.5) })
        end
    end
    return people
end

function PlaceableOfficeTeam.getTeam(farmId)
    local mod, contractor = getContractor()
    if mod == nil or contractor == nil or contractor.Staff == nil or farmId == nil or farmId == 0 then
        return {}
    end
    local ok, people = pcall(readTeam, farmId)
    if ok then
        return people
    end
    report(people)
    return {}
end

-- Photos ----------------------------------------------------------------------

-- The game's picture of the person's face, or nil.
local function getPicture(person)
    local mod = getContractor()
    local style = mod.TCWorkerAppearance ~= nil and mod.TCWorkerAppearance.getPlayerStyle(person.source) or nil
    local config = style ~= nil and style.configs ~= nil and style.configs.face or nil
    local item = config ~= nil and config:getSelectedItem() or nil
    local filename = item ~= nil and item.iconFilename or nil
    if type(filename) ~= "string" or filename == "" then
        return nil
    end
    return (string.gsub(filename, "^%$", ""))
end

local function showPhoto(team, card, person)
    if card.photo == nil or card.blank == nil then
        return
    end
    local filename = nil
    if person ~= nil then
        local ok, result = pcall(getPicture, person)
        if ok then
            filename = result
        else
            report(result)
        end
    end
    if filename == card.filename then
        return
    end
    card.filename = filename
    if filename ~= nil then
        if team.photos[filename] == nil then
            team.photos[filename] = setMaterialDiffuseMapFromFile(team.photoMaterial, filename, true, true, false)
        end
        setMaterial(card.photo, team.photos[filename], 0)
    end
    setVisibility(card.photo, filename ~= nil)
    setVisibility(card.blank, filename == nil)
end

-- The placeable ---------------------------------------------------------------

function PlaceableOfficeTeam:onLoad(savegame)
    if not self.isClient then
        return
    end
    local node = function(key)
        return self.xmlFile:getValue("placeable.officeTeam" .. key, nil, self.components, self.i3dMappings)
    end
    local parent = node("#root")
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(PlaceableOfficeAward.OVERLAY, self.baseDirectory), false, false)
    if parent == nil or overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the letters for the staff cards")
        return
    end
    local team = { overlay = overlay, requestId = requestId, cards = {}, page = 0, pageMs = 0, wait = 300 + math.random(0, 700), distance = math.huge,
        bar = node("#bar"), star = node("#star"), inks = {}, photos = {} }
    for _, name in ipairs({ "light", "dark", "green" }) do
        local ink = node("#" .. name)
        team.inks[name] = ink ~= nil and getMaterial(ink, 0) or nil
    end
    self.xmlFile:iterate("placeable.officeTeam.card", function(_, key)
        local card = { nodes = {}, photoRight = self.xmlFile:getValue(key .. "#photoRight", false),
            blank = self.xmlFile:getValue(key .. "#blank", nil, self.components, self.i3dMappings),
            photo = self.xmlFile:getValue(key .. "#photo", nil, self.components, self.i3dMappings) }
        if card.photo ~= nil then
            team.photoMaterial = team.photoMaterial or getMaterial(card.photo, 0)
            setVisibility(card.photo, false)
        end
        card.root = createTransformGroup("staffCard")
        link(parent, card.root)
        setTranslation(card.root, numbers(self.xmlFile:getValue(key .. "#translation")))
        table.insert(team.cards, card)
    end)
    self.officeTeam = team
end

function PlaceableOfficeTeam:onDelete()
    local team = self.officeTeam
    if team == nil then
        return
    end
    self.officeTeam = nil
    delete(team.overlay)
    g_i3DManager:releaseSharedI3DFile(team.requestId)
end

local function getDistance(node)
    local camera = g_cameraManager ~= nil and g_cameraManager:getActiveCamera() or nil
    if camera == nil or camera == 0 then
        return math.huge
    end
    local x, y, z = getWorldTranslation(node)
    local cx, cy, cz = getWorldTranslation(camera)
    return math.sqrt((x - cx) ^ 2 + (y - cy) ^ 2 + (z - cz) ^ 2)
end

function PlaceableOfficeTeam:onUpdate(dt)
    local team = self.officeTeam
    if team == nil or #team.cards == 0 then
        return
    end
    self:raiseActive()
    team.pageMs = team.pageMs + dt
    team.wait = team.wait - dt
    if team.wait <= 0 then
        team.distance = getDistance(team.cards[1].root)
        local near = team.distance < PlaceableOfficeTeam.TEXT_DISTANCE
        team.wait = near and PlaceableOfficeTeam.UPDATE_MS or 1000
        if near then
            self:updateOfficeTeam()
        end
    end
end

-- Writes one card, in units from its upper left corner.
local function writeCard(team, card, person)
    for _, node in ipairs(card.nodes) do
        delete(node)
    end
    card.nodes = {}
    local unit, shapes, index = PlaceableOfficeTeam.UNIT, getChildAt(team.overlay, 0), PlaceableOfficeAward.getLetterIndex()
    local function put(shape, x, y, z, sx, sy, material)
        local node = clone(shape, false, false, false)
        link(card.root, node)
        setVisibility(node, true)
        setTranslation(node, (x - 500) * unit, (320 - y) * unit, z)
        setScale(node, sx, sy, 1)
        if material ~= nil then
            setMaterial(node, material, 0)
        end
        table.insert(card.nodes, node)
    end
    -- size is the height of a capital; align 0 is from the left, 1 from the right
    local function write(text, x, y, size, room, align, ink)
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
            put(getChildAt(shapes, item[1]), x - align * width * size + item[2] * size, y + size / 2, 0.0016, size * unit, size * unit, team.inks[ink])
        end
    end
    local left = card.photoRight and 50 or 400
    if person == nil then
        write("Position open", left, 146, 27, 540, 0, "dark")
        return
    end
    write(person.name, 36, 46, 38, 920, 0, "light")
    write(person.role, left, 146, 27, 550, 0, "dark")
    for i, row in ipairs(person.rows) do
        local y = 222 + (i - 1) * 98
        write(row[1], left, y, 25, 400, 0, "dark")
        write(string.format("%d/%d", row[2], row[3]), left + 550, y, 27, 140, 1, "green")
        local steps = math.max(math.min(row[2] / row[3], 1), 0) * 10
        if steps > 0 then
            put(team.bar, left, y + 37, 0.0016, (steps * 56 - 10) * unit, 22 * unit)
        end
    end
    for i = 1, person.stars do
        put(team.star, (card.photoRight and 328 or 424) + (i - 1) * 62, 556, 0.0016, 1, 1)
    end
    if person.note ~= nil then
        write(person.note, card.photoRight and 50 or 950, 556, 22, 210, card.photoRight and 0 or 1, "dark")
    end
end

function PlaceableOfficeTeam:updateOfficeTeam()
    local team = self.officeTeam
    local farmId = self:getOwnerFarmId()
    if self.propertyState == PlaceablePropertyState.CONSTRUCTION_PREVIEW or farmId == nil or farmId == 0 then
        farmId = g_currentMission:getFarmId()
    end
    local people = PlaceableOfficeTeam.getTeam(farmId)
    local pages = math.max(math.ceil(#people / #team.cards), 1)
    if team.pageMs >= PlaceableOfficeTeam.PAGE_MS then
        team.pageMs = 0
        team.page = team.page + 1
    end
    team.page = team.page % pages
    for i, card in ipairs(team.cards) do
        local person = people[team.page * #team.cards + i]
        local parts = { person ~= nil and "someone" or "nobody" }
        if person ~= nil then
            for _, text in ipairs({ person.name, person.role, person.note or "", person.stars }) do
                table.insert(parts, tostring(text))
            end
            for _, row in ipairs(person.rows) do
                table.insert(parts, row[1] .. row[2])
            end
        end
        local signature = table.concat(parts, "|")
        if signature ~= card.signature then
            card.signature = signature
            writeCard(team, card, person)
        end
        card.person = person
        showPhoto(team, card, person)
    end
end
