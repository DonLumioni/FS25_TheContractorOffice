-- Writes live lists from The Contractor (by Ozz) on boards and screens:
--   jobs      its Jobs tab on the whiteboard, with who is on each job
--   notes     the same jobs as sticky notes on the job board, a column a day
--   supplies  its Supplies tab: supplies and bales in stock
--   parts     the storekeeper's screen: what FS25_AdvancedDamageSystem's
--             workshop needs, as The Contractor counts it
--   jobList   its Jobs tab again, for a computer screen
--   finances  its Finances tab: unpaid invoices, this year and the cash flow
--   overheads the overheads in its Finances tab
-- A screen can also take turns: layouts="home jobList supplies" shows each for
-- some minutes. "home" is the screen as the item's model has it.
-- Everything is read from The Contractor's own lists (TCJobList,
-- TCSupplyStock, TCADSStock), which every player's game has, so nothing is
-- saved or sent. A list is only read while somebody is near enough to read it.
-- The letters are shapes in the two i3d files.
PlaceableOfficeBoard = {}
PlaceableOfficeBoard.UPDATE_MS = 10000   -- how often a list is read, and a page turned
PlaceableOfficeBoard.DISTANCE = 35       -- metres
PlaceableOfficeBoard.SPACE = 0.40        -- widths are in capital heights
PlaceableOfficeBoard.reported = {}
PlaceableOfficeBoard.MINUTES = 5         -- real minutes, how long a screen that takes turns shows each list
PlaceableOfficeBoard.TURN_GAP = 0.0016   -- the picture is this far behind its text, in metres
PlaceableOfficeBoard.PICTURES = { supplies = "s_supplies", jobList = "s_jobs", parts = "s_stores", finances = "s_finances", overheads = "s_overheads" }
PlaceableOfficeBoard.numTurning = 0      -- so that screens near each other start with different lists
PlaceableOfficeBoard.SMALLEST = 0.60     -- a long text shrinks this far, then it is cut
PlaceableOfficeBoard.JOB_ROWS = 8
PlaceableOfficeBoard.NOTES = 4
PlaceableOfficeBoard.INVOICES = 4
PlaceableOfficeBoard.STOCK_ROWS = 10
-- The job board, in metres from the middle of its face: columns, rows and notes.
PlaceableOfficeBoard.COLUMNS = 5
PlaceableOfficeBoard.COLUMN_NOTES = 3
PlaceableOfficeBoard.COLUMN_WIDTH = 0.252
PlaceableOfficeBoard.NOTE = { width = 0.206, height = 0.186, top = 0.135, step = 0.220, head = 0.034 }
PlaceableOfficeBoard.PINS = { "pinRed", "pinBlue", "pinYellow", "pinGreen" }
-- In each file, squares in these colours come first and then the letters.
PlaceableOfficeBoard.STYLES = {
    screen = { file = "i3d/officeScreenText.i3d", colours = { white = 0, yellow = 1, grey = 2, green = 3, red = 4, track = 5 }, letters = {
--SCREEN--
    } },
    hand = { file = "i3d/officeHandText.i3d", colours = { black = 0, blue = 1, green = 2, red = 3, white = 4,
        noteYellow = 5, noteGreen = 6, noteBlue = 7, noteOrange = 8, noteWhite = 9, noteHead = 10, noteLine = 11, pinRed = 12, pinBlue = 13, pinYellow = 14, pinGreen = 15 }, letters = {
--HAND--
    } }
}

function PlaceableOfficeBoard.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeBoard.registerXMLPaths(schema, basePath)
    -- one board, or several <screen> on one piece of furniture
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeBoard#root", "Node the text is placed under")
    for _, key in ipairs({ basePath .. ".officeBoard", basePath .. ".officeBoard.screen(?)" }) do
        schema:register(XMLValueType.STRING, key .. "#layout", "jobs, notes, jobList, supplies, parts, finances or overheads")
        schema:register(XMLValueType.STRING, key .. "#layouts", "Several layouts that take turns, with home for the model's own screen")
        schema:register(XMLValueType.FLOAT, key .. "#minutes", "How long each of them shows, in real minutes", PlaceableOfficeBoard.MINUTES)
        schema:register(XMLValueType.FLOAT, key .. "#tilt", "Leaning back, in degrees, for a face that isn't turned", 0)
        schema:register(XMLValueType.STRING, key .. "#translation", "Middle of the face, x y z in metres")
        schema:register(XMLValueType.FLOAT, key .. "#turn", "Turned about the upright axis, in degrees", 0)
        schema:register(XMLValueType.FLOAT, key .. "#width", "Width of the face", 1.2)
        schema:register(XMLValueType.FLOAT, key .. "#height", "Height of the face", 0.75)
    end
end

function PlaceableOfficeBoard.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeBoard", PlaceableOfficeBoard.updateOfficeBoard)
end

function PlaceableOfficeBoard.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeBoard)
    SpecializationUtil.registerEventListener(placeableType, "onUpdate", PlaceableOfficeBoard)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeBoard)
end

local function numbers(text)
    local values = {}
    for value in string.gmatch(text or "", "%S+") do
        table.insert(values, tonumber(value))
    end
    return values[1] or 0, values[2] or 0, values[3] or 0
end

-- Gives a board that takes turns its list of layouts and a picture to cover
-- the model's screen with. It shows the model's own screen until then.
local function loadTurns(self, board, layouts, minutes)
    local filename = Utils.getFilename(PlaceableOfficeLogo.OVERLAY, self.baseDirectory)
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(filename, false, false)
    if overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the picture for a screen")
        return
    end
    board.picture = clone(getChildAt(getChildAt(overlay, 0), PlaceableOfficeLogo.SHAPES.screen), false, false, false)
    board.pictureMaterial, board.pictureRequestId = getMaterial(board.picture, 0), requestId
    delete(overlay)
    link(board.root, board.picture)
    setTranslation(board.picture, 0, 0, -PlaceableOfficeBoard.TURN_GAP)
    setScale(board.picture, board.width, board.height, 1)
    setVisibility(board.root, false)
    board.turns = {}
    for layout in string.gmatch(layouts, "%S+") do
        table.insert(board.turns, layout)
    end
    board.turn = PlaceableOfficeBoard.numTurning % #board.turns
    PlaceableOfficeBoard.numTurning = PlaceableOfficeBoard.numTurning + 1
    board.turnMs = minutes * 60000
    board.shownMs = board.turnMs   -- the first turn comes with the first update
end

local function loadBoard(self, parent, key)
    local layout = self.xmlFile:getValue(key .. "#layout") or "jobs"
    local style = PlaceableOfficeBoard.STYLES[self.xmlFile:getValue(key .. "#layouts") == nil and (layout == "jobs" or layout == "notes") and "hand" or "screen"]
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(style.file, self.baseDirectory), false, false)
    if overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the letters for a board")
        return
    end
    local root = createTransformGroup("boardText")
    link(parent, root)
    setTranslation(root, numbers(self.xmlFile:getValue(key .. "#translation")))
    setRotation(root, -math.rad(self.xmlFile:getValue(key .. "#tilt", 0)), math.rad(self.xmlFile:getValue(key .. "#turn", 0)), 0)
    local board = { root = root, overlay = overlay, requestId = requestId, style = style, layout = layout, nodes = {}, page = 0,
        -- several boards placed together don't all work in the same moment
        wait = 500 + math.random(0, 1500),
        width = self.xmlFile:getValue(key .. "#width", 1.2),
        height = self.xmlFile:getValue(key .. "#height", 0.75) }
    table.insert(self.officeBoards, board)
    local layouts = self.xmlFile:getValue(key .. "#layouts")
    if layouts ~= nil then
        board.layout = "home"
        loadTurns(self, board, layouts, self.xmlFile:getValue(key .. "#minutes", PlaceableOfficeBoard.MINUTES))
    end
end

function PlaceableOfficeBoard:onLoad(savegame)
    if not self.isClient then
        return
    end
    local parent = self.xmlFile:getValue("placeable.officeBoard#root", nil, self.components, self.i3dMappings)
    if parent == nil then
        Logging.warning("TheContractorOffice: a board has no place for its text")
        return
    end
    self.officeBoards = {}
    self.xmlFile:iterate("placeable.officeBoard.screen", function(_, key)
        loadBoard(self, parent, key)
    end)
    if #self.officeBoards == 0 then
        loadBoard(self, parent, "placeable.officeBoard")
    end
end

function PlaceableOfficeBoard:onDelete()
    for _, board in ipairs(self.officeBoards or {}) do
        delete(board.overlay)
        g_i3DManager:releaseSharedI3DFile(board.requestId)
        if board.pictureRequestId ~= nil then
            g_i3DManager:releaseSharedI3DFile(board.pictureRequestId)
        end
    end
    self.officeBoards = nil
end

local function isNear(node)
    local camera = g_cameraManager ~= nil and g_cameraManager:getActiveCamera() or nil
    if camera == nil or camera == 0 then
        return true
    end
    local x, y, z = getWorldTranslation(node)
    local cx, cy, cz = getWorldTranslation(camera)
    return (x - cx) ^ 2 + (y - cy) ^ 2 + (z - cz) ^ 2 < PlaceableOfficeBoard.DISTANCE ^ 2
end

function PlaceableOfficeBoard:onUpdate(dt)
    if self.officeBoards == nil then
        return
    end
    self:raiseActive()
    for _, board in ipairs(self.officeBoards) do
        board.wait = board.wait - dt
        if board.turns ~= nil then
            local isDue = board.shownMs >= board.turnMs
            board.shownMs = board.shownMs + dt
            if not isDue and board.shownMs >= board.turnMs then
                board.wait = 0
            end
        end
        if board.wait <= 0 then
            local near = isNear(board.root)
            board.wait = near and PlaceableOfficeBoard.UPDATE_MS or 1000
            if near then
                self:updateOfficeBoard(board)
            end
        end
    end
end

-- Reading The Contractor's lists -------------------------------------------------

-- Runs a reader. The Contractor changes often, so a fault in reading it only
-- leaves the board with a message, and is written to the log once.
local function read(func, ...)
    local ok, result = pcall(func, ...)
    if ok then
        return result
    end
    if not PlaceableOfficeBoard.reported[tostring(result)] then
        PlaceableOfficeBoard.reported[tostring(result)] = true
        Logging.warning("TheContractorOffice: could not read The Contractor's lists: %s", tostring(result))
    end
    return nil
end

local function getContractor()
    return FS25_TheContractor, g_currentMission ~= nil and g_currentMission.TheContractor or nil
end

-- "Field 12", or the place The Contractor names when it isn't just a number.
function PlaceableOfficeBoard.getPlace(job)
    local place = tostring(job:getLocationText() or "")
    return tonumber(place) ~= nil and "Field " .. place or place
end

-- Who is on a job, and whether somebody is.
function PlaceableOfficeBoard.getCrew(job, staff, mod)
    local names = {}
    for _, id in ipairs(job:getWorkerIds()) do
        local worker = staff ~= nil and staff:getWorker(job.farmId, id) or nil
        if worker ~= nil then
            table.insert(names, tostring(mod.TheContractorStaff.getListName(worker)))
        end
    end
    if #names > 1 then   -- first names, so both fit
        for i, name in ipairs(names) do
            names[i] = string.match(name, "^%S+") or name
        end
    end
    if #names > 0 then
        return table.concat(names, " + "), true
    elseif job:isPostedOut() then
        return "Posted out", true
    elseif job:isWorkshop() then
        return "Workshop", true
    elseif job.state == mod.TheContractorJob.STATE.ACCEPTED then
        return "Not assigned", false
    end
    return tostring(job:getPlayerName()), true
end

-- The Jobs tab: { due, isToday, text, colour, crew, hasCrew }..., and the jobs.
function PlaceableOfficeBoard.getJobs(farmId)
    local mod, contractor = getContractor()
    local rows = {}
    local jobs = mod.TCJobList.build(contractor.Jobs:getAllJobs(farmId), "all")
    local today = g_currentMission.environment.currentMonotonicDay
    for _, job in ipairs(jobs) do
        local isReady = mod.TCJobList.isReadyNow(job)
        local day = isReady and job.deadlineDay or job.readyDay
        local isWorking = job.state == mod.TheContractorJob.STATE.IN_PROGRESS
        local row = { isToday = isReady and day ~= nil and day <= today, due = "", day = day or math.huge, id = job.id }
        if row.isToday then
            row.due = "Today"
        elseif day ~= nil then
            row.due = (isReady and "" or "From ") .. mod.TCCalendar.formatDayShort(day)
        end
        row.heading = row.due
        row.title, row.place = tostring(job:getListTitle()), PlaceableOfficeBoard.getPlace(job)
        row.text = string.format("%s - %s", row.title, row.place)
        local done = math.floor(job.completionPercentage or 0)
        row.done = done
        if done > 0 then
            row.due = string.format("%s %d%%", row.due, done)
        end
        row.colour = (isWorking or done > 0) and "green" or "blue"
        if isReady then
            row.crew, row.hasCrew = PlaceableOfficeBoard.getCrew(job, contractor.Staff, mod)
        else
            row.crew, row.hasCrew = "Not ready yet", true   -- The Contractor gives it nobody until then
        end
        if row.colour == "green" then
            row.note = "noteGreen"
        elseif not isReady then
            row.note = "noteWhite"
        elseif not row.hasCrew then
            row.note = "noteOrange"
        else
            row.note = (job:isPostedOut() or job:isWorkshop()) and "noteBlue" or "noteYellow"
        end
        table.insert(rows, row)
    end
    return { rows = rows, jobs = jobs }
end

-- What needs doing about the jobs, the most pressing first.
function PlaceableOfficeBoard.getNotes(farmId, list)
    local mod = getContractor()
    local notes, seen = {}, {}
    local function add(text)
        if text ~= nil and not seen[text] then
            seen[text] = true
            table.insert(notes, text)
        end
    end
    if #list.rows > PlaceableOfficeBoard.JOB_ROWS then
        add(string.format("%d more jobs booked", #list.rows - PlaceableOfficeBoard.JOB_ROWS))
    end
    local without = 0
    for _, row in ipairs(list.rows) do
        without = without + (row.hasCrew and 0 or 1)
    end
    if without > 0 then
        add(without == 1 and "1 job needs staff" or string.format("%d jobs need staff", without))
    end
    for _, job in ipairs(list.jobs) do
        add(job:getSupplyStatusText())
    end
    for _, supply in ipairs(read(mod.TCSupplyStock.getSupplies, farmId) or {}) do
        if supply.isLow and supply.amount > 0 then
            add("Low on " .. supply.title)
        end
    end
    if #notes == 0 then
        add(#list.rows == 0 and "Find some work!" or "All jobs covered")
    end
    return notes
end

-- "Farm tank", or "Farm tank +2" when it is in more places.
local function describePlaces(names)
    if #names == 0 then
        return ""
    end
    return #names == 1 and names[1] or string.format("%s +%d", names[1], #names - 1)
end

-- The Supplies tab: what there is first, then what has run out.
function PlaceableOfficeBoard.getSupplies(farmId)
    local mod = getContractor()
    local rows, empty = {}, {}
    for _, supply in ipairs(mod.TCSupplyStock.getSupplies(farmId)) do
        local names = {}
        for _, group in ipairs({ supply.storages, supply.pallets }) do
            for _, store in ipairs(group) do
                if store.amount > 0 then
                    table.insert(names, tostring(store.name))
                end
            end
        end
        local row = { name = supply.title, where = describePlaces(names), ratio = supply.ratio, isLow = supply.isLow }
        if #supply.heldJobs > 0 then
            row.chip = #supply.heldJobs == 1 and "1 job waiting" or string.format("%d jobs waiting", #supply.heldJobs)
            row.isLow, row.ratio = true, nil
        end
        if supply.amount > 0 then
            row.amount = mod.TCJobSupplies.formatQuantity(supply.fillTypeIndex, supply.amount)
            table.insert(rows, row)
        else
            row.amount, row.isEmpty = "None", #supply.heldJobs == 0
            table.insert(row.isEmpty and empty or rows, row)
        end
    end
    local bales = mod.TheContractorYardBales
    for fillTypeIndex, sizes in pairs(bales ~= nil and read(bales.getHoldings, farmId) or {}) do
        local count = 0
        for _, number in pairs(sizes) do
            count = count + number
        end
        if count > 0 then
            table.insert(rows, { name = string.format("%s bales", g_fillTypeManager:getFillTypeTitleByIndex(fillTypeIndex) or "?"),
                where = "", amount = tostring(count), isBales = true })
        end
    end
    -- pairs has no order of its own; the supplies stay as The Contractor has them
    for i, row in ipairs(rows) do
        row.order = i
    end
    table.sort(rows, function(a, b)
        if a.isBales ~= b.isBales then
            return not a.isBales
        elseif a.isBales then
            return a.name < b.name
        end
        return a.order < b.order
    end)
    for _, row in ipairs(empty) do
        table.insert(rows, row)
    end
    return rows
end

-- The two workshop views of the Supplies tab, or nil without the damage mod.
function PlaceableOfficeBoard.getParts(farmId)
    local mod = getContractor()
    local stock = mod.TCADSStock
    if not stock.isAvailable() then
        return nil
    end
    local rows = {}
    for _, item in ipairs(stock.getConsumableRows(farmId)) do
        local row = { name = item.name, where = "" }
        if item.fillTypeIndex ~= nil then
            row.amount = mod.TCJobSupplies.formatQuantity(item.fillTypeIndex, item.amount)
            row.where = item.tierText or ""
        else
            row.amount = string.format("%d", math.floor(item.amount))
        end
        if item.isUsed then
            row.chip = "Used"
        elseif item.capacity ~= nil then
            row.ratio = math.min(item.amount / item.capacity, 1)
            row.isLow = row.ratio < (mod.TCSupplyStock.LOW_RATIO or 0.2)
        end
        table.insert(rows, row)
    end
    for _, item in ipairs(stock.getPartBoxRows(farmId)) do
        local names = {}
        for _, fit in ipairs(item.fits) do
            table.insert(names, tostring(fit.vehicleName))
        end
        local row = { name = item.name, where = describePlaces(names), amount = string.format("%d", item.count) }
        if item.tierText ~= nil and item.tierText ~= "" then
            row.name = string.format("%s, %s", item.name, item.tierText)
        end
        if item.reserved ~= nil and item.reserved > 0 then
            row.chip = string.format("%d reserved", item.reserved)
        elseif item.isUsed then
            row.chip = "Used"
        end
        table.insert(rows, row)
    end
    return rows
end

-- Tomorrow's weather, for the ring on the whiteboard.
local function getTomorrow()
    local forecast = PlaceableOfficeWeather ~= nil and read(PlaceableOfficeWeather.getForecast, 2, false) or nil
    local name = forecast ~= nil and forecast.days[2].name or nil
    return name ~= nil and PlaceableOfficeWeather.TEXTS[name] .. " tomorrow" or "Check the weather!"
end

-- Everything a board shows, as a list of { text or bar, x, y, size, room, align, colour }.
-- x and y are parts of the width and height from the middle of the face.
function PlaceableOfficeBoard.getJobItems(farmId)
    local mod, contractor = getContractor()
    local items = {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x, y = y, size = size, room = room, align = align, colour = colour })
    end
    -- the places the board's picture was drawn for, 1536 by 1024
    local function px(x) return x / 1536 - 0.5 end
    local function py(y) return 0.5 - y / 1024 end
    write(getTomorrow(), px(1310), py(700), 0.036, 260 / 1536, 0.5, "blue")
    local list = mod ~= nil and contractor ~= nil and mod.TCJobList ~= nil and read(PlaceableOfficeBoard.getJobs, farmId) or nil
    if list == nil then
        write(mod == nil and "Needs The Contractor mod" or "No job list yet", px(230), py(225), 0.040, 600 / 1536, 0, "blue")
        return items
    end
    for i = 1, math.min(#list.rows, PlaceableOfficeBoard.JOB_ROWS) do
        local row = list.rows[i]
        local y = py(225 + (i - 1) * 84)
        write(row.due, px(66), y, 0.036, 172 / 1536, 0, row.isToday and "red" or "black")
        write(row.text, px(252), y, 0.040, 560 / 1536, 0, row.colour)
        write(row.crew, px(1094), y, 0.036, 252 / 1536, 1, row.hasCrew and "black" or "red")
    end
    if #list.rows == 0 then
        write("Nothing booked in", px(252), py(225), 0.040, 560 / 1536, 0, "blue")
    end
    for i, note in ipairs(read(PlaceableOfficeBoard.getNotes, farmId, list) or {}) do
        if i <= PlaceableOfficeBoard.NOTES then
            write("- " .. note, px(1150), py(290 + (i - 1) * 74), 0.036, 330 / 1536, 0, "black")
        end
    end
    return items
end

-- The jobs in columns, the first day first. A busy day goes on in the next
-- column, and what still doesn't fit is counted on the last note.
function PlaceableOfficeBoard.getColumns(rows)
    local sorted, columns = {}, {}
    for i, row in ipairs(rows) do
        table.insert(sorted, row)
        row.order = i
        row.sortDay = row.isToday and 0 or row.day
    end
    table.sort(sorted, function(a, b)
        if a.sortDay ~= b.sortDay then
            return a.sortDay < b.sortDay
        elseif a.heading ~= b.heading then
            return a.heading < b.heading
        end
        return a.order < b.order
    end)
    for _, row in ipairs(sorted) do
        local column = columns[#columns]
        if column == nil or column.heading ~= row.heading or #column.rows == PlaceableOfficeBoard.COLUMN_NOTES then
            column = { heading = row.heading, rows = {} }
            table.insert(columns, column)
        end
        table.insert(column.rows, row)
    end
    -- the last column takes all the later days
    local last = columns[PlaceableOfficeBoard.COLUMNS]
    while #columns > PlaceableOfficeBoard.COLUMNS do
        local column = table.remove(columns, PlaceableOfficeBoard.COLUMNS + 1)
        if column.heading ~= last.heading then
            last.heading = "Later"
        end
        for _, row in ipairs(column.rows) do
            table.insert(last.rows, row)
        end
    end
    local left = last ~= nil and #last.rows - PlaceableOfficeBoard.COLUMN_NOTES or 0
    if left > 0 then
        for _ = 0, left do
            table.remove(last.rows)
        end
        table.insert(last.rows, { title = string.format("+ %d more", left + 1), place = "jobs booked", crew = "", note = "noteWhite" })
    end
    return columns
end

-- The job board: a sticky note for each job, under the day it is due.
function PlaceableOfficeBoard.getNoteItems(farmId, width, height)
    local mod, contractor = getContractor()
    local items = {}
    local paper = PlaceableOfficeBoard.NOTE
    local function add(item, x, y, room, size, cx, cy, tilt)
        item.x, item.y, item.room, item.size = x / width, y / height, room / width, size / height
        item.cx, item.cy, item.tilt = cx, cy, tilt
        table.insert(items, item)
    end
    local function addNote(row, x, y)
        local seed = row.id ~= nil and tonumber(row.id) or 3
        local tilt = ((seed * 7) % 9 - 4) * 0.011
        local left, top = x - paper.width / 2, y + paper.height / 2
        add({ bar = 1, colour = row.note, z = -0.0070 }, left, y, paper.width, paper.height, x, y, tilt)
        add({ bar = 1, colour = "noteHead", z = -0.0052 }, left, top - paper.head / 2, paper.width, paper.head, x, y, tilt)
        add({ pin = true, colour = PlaceableOfficeBoard.PINS[seed % 4 + 1], z = -0.0052 }, x, top - 0.003, 0, 0, x, y, tilt)
        local function write(text, dy, size, colour)
            add({ text = text, align = 0.5, colour = colour, z = -0.0034 }, x, top - dy, paper.width - 0.016, size, x, y, tilt)
        end
        if row.id ~= nil then
            local more = row.when or (row.done or 0) > 0 and string.format("%d%% done", row.done) or nil
            write(string.format("JOB %s", row.id) .. (more ~= nil and " - " .. more or ""), 0.0225, 0.0135, "white")
        end
        write(row.title, 0.060, 0.0240, "blue")
        write(row.place, 0.104, 0.0190, "black")
        write(row.crew, 0.150, 0.0190, row.note == "noteOrange" and "red" or "black")
        for _, dy in ipairs({ 0.082, 0.126 }) do
            add({ bar = 1, colour = "noteLine", z = -0.0052 }, left + 0.012, top - dy, paper.width - 0.024, 0.0012, x, y, tilt)
        end
    end
    local function addMessage(title, place)
        addNote({ title = title, place = place, crew = "", note = "noteYellow" }, 0, paper.top)
    end
    local list = mod ~= nil and contractor ~= nil and mod.TCJobList ~= nil and read(PlaceableOfficeBoard.getJobs, farmId) or nil
    if list == nil then
        addMessage(mod == nil and "Needs" or "No job list", mod == nil and "The Contractor mod" or "yet")
        return items
    elseif #list.rows == 0 then
        addMessage("No jobs booked", "Find some work!")
        return items
    end
    for i, column in ipairs(PlaceableOfficeBoard.getColumns(list.rows)) do
        local x = (i - (PlaceableOfficeBoard.COLUMNS + 1) / 2) * PlaceableOfficeBoard.COLUMN_WIDTH
        add({ text = column.heading, align = 0.5, colour = column.heading == "Today" and "red" or "black", z = 0.0014 },
            x, 0.285, PlaceableOfficeBoard.COLUMN_WIDTH - 0.020, 0.027, x, 0.285, 0)
        for k, row in ipairs(column.rows) do
            addNote({ id = row.id, when = column.heading == "Later" and row.heading or nil, done = row.done, title = string.gsub(row.title, "%s*%b()%s*$", "", 1), place = row.place, crew = row.crew, note = row.note },
                x, paper.top - (k - 1) * paper.step)
        end
    end
    return items
end

function PlaceableOfficeBoard.getStockItems(layout, farmId, page)
    local mod, contractor = getContractor()
    local isParts = layout == "parts"
    local items = {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x, y = y, size = size, room = room, align = align, colour = colour })
    end
    write(isParts and "WORKSHOP STORES" or "SUPPLIES IN STOCK", -0.472, 0.437, 0.048, 0.60, 0, "yellow")
    local rows, problem = nil, nil
    if mod == nil or contractor == nil or mod.TCSupplyStock == nil or mod.TCADSStock == nil then
        problem = "Needs The Contractor mod"
    else
        rows = read(isParts and PlaceableOfficeBoard.getParts or PlaceableOfficeBoard.getSupplies, farmId)
        if rows == nil then
            problem = isParts and "No parts list: needs Advanced Damage System" or "No supplies list yet"
        elseif #rows == 0 then
            problem = "Nothing in stock"
        end
    end
    if problem ~= nil then
        write(problem, 0, 0, 0.040, 0.9, 0.5, "white")
        return items, 1
    end
    local perPage = PlaceableOfficeBoard.STOCK_ROWS
    local pages = math.ceil(#rows / perPage)
    page = page % pages
    if pages > 1 then
        write(string.format("Page %d of %d", page + 1, pages), 0.472, 0.437, 0.032, 0.25, 1, "white")
    end
    write("Item", -0.472, 0.340, 0.026, 0.3, 0, "yellow")
    write(isParts and "Type / fits" or "Where", -0.095, 0.340, 0.026, 0.2, 0, "yellow")
    write(isParts and "Level" or "Storage level", 0.150, 0.340, 0.026, 0.2, 0, "yellow")
    write("In stock", 0.472, 0.340, 0.026, 0.16, 1, "yellow")
    for i = 1, perPage do
        local row = rows[page * perPage + i]
        if row ~= nil then
            local y = 0.340 - i * 0.0735
            write(row.name, -0.472, y, 0.034, 0.360, 0, row.isEmpty and "grey" or "white")
            write(row.where, -0.095, y, 0.026, 0.225, 0, "grey")
            if row.chip ~= nil then
                write(row.chip, 0.150, y, 0.028, 0.170, 0, row.isLow and "red" or "yellow")
            elseif row.ratio ~= nil then
                table.insert(items, { bar = 1, x = 0.150, y = y, size = 0.024, room = 0.150, colour = "track" })
                table.insert(items, { bar = math.max(row.ratio, 0.01), x = 0.150, y = y, size = 0.024, room = 0.150, colour = row.isLow and "red" or "green" })
            end
            write(row.amount, 0.472, y, 0.034, 0.150, 1, row.isEmpty and "grey" or row.isLow and "red" or "white")
        end
    end
    local low = {}
    for _, row in ipairs(rows) do
        if row.isLow and not row.isEmpty then
            table.insert(low, row.name)
        end
    end
    if #low > 0 then
        write("Running low: " .. table.concat(low, ", "), -0.472, -0.455, 0.030, 0.944, 0, "red")
    else
        write("No low stock", -0.472, -0.455, 0.030, 0.944, 0, "green")
    end
    return items, pages
end

-- The computer screens ------------------------------------------------------------

-- A list of things to show with a function that writes text into it.
local function newScreen(title)
    local items = {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x, y = y, size = size, room = room, align = align, colour = colour })
    end
    write(title, -0.472, 0.437, 0.048, 0.60, 0, "yellow")
    return items, write
end

-- The rows of one page, and how many pages there are.
local function getPage(rows, page, write)
    local perPage = PlaceableOfficeBoard.STOCK_ROWS
    local pages = math.max(math.ceil(#rows / perPage), 1)
    page = page % pages
    if pages > 1 then
        write(string.format("Page %d of %d", page + 1, pages), 0.472, 0.437, 0.032, 0.25, 1, "white")
    end
    local shown = {}
    for i = 1, perPage do
        table.insert(shown, rows[page * perPage + i])
    end
    return shown, pages
end

function PlaceableOfficeBoard.getJobListItems(farmId, page)
    local mod, contractor = getContractor()
    local items, write = newScreen("CONTRACTOR JOBS")
    local list = mod ~= nil and contractor ~= nil and mod.TCJobList ~= nil and read(PlaceableOfficeBoard.getJobs, farmId) or nil
    if list == nil or #list.rows == 0 then
        write(mod == nil and "Needs The Contractor mod" or list == nil and "No job list yet" or "Nothing booked in", 0, 0, 0.040, 0.9, 0.5, "white")
        return items, 1
    end
    local rows, pages = getPage(list.rows, page, write)
    write("Due", -0.472, 0.340, 0.026, 0.17, 0, "yellow")
    write("Job", -0.290, 0.340, 0.026, 0.3, 0, "yellow")
    write("Where", 0.035, 0.340, 0.026, 0.2, 0, "yellow")
    write("Who's on it", 0.255, 0.340, 0.026, 0.2, 0, "yellow")
    for i, row in ipairs(rows) do
        local y = 0.340 - i * 0.0735
        write(row.due, -0.472, y, 0.030, 0.172, 0, row.isToday and "red" or "white")
        write(row.title, -0.290, y, 0.032, 0.315, 0, row.colour == "green" and "green" or "white")
        write(row.place, 0.035, y, 0.028, 0.210, 0, "white")
        write(row.crew, 0.255, y, 0.030, 0.217, 0, row.hasCrew and "white" or "red")
    end
    write(table.concat(read(PlaceableOfficeBoard.getNotes, farmId, list) or {}, "   |   "), -0.472, -0.455, 0.030, 0.944, 0, "yellow")
    return items, pages
end

local function money(amount)
    return g_i18n:formatMoney(amount or 0, 0, true, true)
end

-- An invoice's due day in words, and whether it is late.
local function describeDue(mod, invoice, today)
    local STATUS = mod.TheContractorFinances.STATUS
    if invoice.status == STATUS.PURSUING then
        return "Being chased", true
    elseif invoice.status == STATUS.OVERDUE or invoice.dueDay < today then
        local days = math.max(today - invoice.dueDay, 1)
        return days == 1 and "1 day overdue" or string.format("%d days overdue", days), true
    end
    return invoice.dueDay == today and "Due today" or "Due " .. mod.TCCalendar.formatDayShort(invoice.dueDay), false
end

-- What the Finances tab shows, as MenuContractor works it out.
function PlaceableOfficeBoard.getFinances(farmId)
    local mod, contractor = getContractor()
    local finances, staff, STATUS = contractor.Finances, contractor.Staff, mod.TheContractorFinances.STATUS
    local farm = g_farmManager:getFarmById(farmId)
    local today = g_currentMission.environment.currentMonotonicDay
    local result = { balance = farm ~= nil and farm:getBalance() or 0, invoices = {}, year = {}, cash = {}, months = {} }
    for _, invoice in ipairs(finances:getOpenInvoices(farmId)) do
        local due, isLate = describeDue(mod, invoice, today)
        table.insert(result.invoices, { title = tostring(finances:getInvoiceTitle(invoice)), due = due, isLate = isLate, amount = invoice.amount })
    end
    local stats = finances:getYearStats(farmId)
    result.yearNumber = stats.year
    result.year = {
        { "Invoiced", stats.invoiced },
        { "Received", (stats.received or 0) + (stats.goodNews or 0) },
        { "Written off", stats.writtenOff },
        { "Wages & training", (stats.wages or 0) + (stats.training or 0) },
        { "Overheads", (stats.overheads or 0) + (stats.disposal or 0) },
        { "Claims, legal & fines", (stats.claims or 0) + (stats.legal or 0) + (stats.fines or 0) }
    }
    if (stats.insurancePayouts or 0) > 0 then
        table.insert(result.year, { "Insurance paid out", stats.insurancePayouts })
    end
    local overdue = finances:getTotal(farmId, STATUS.OVERDUE) + finances:getTotal(farmId, STATUS.PURSUING)
    result.cash = {
        { "Balance", result.balance, result.balance < 0 },
        { "Outstanding", finances:getTotal(farmId, STATUS.OUTSTANDING) },
        { "Overdue", overdue, overdue > 0 },
        { "Salary bill a month", staff:getWageBill(farmId) }
    }
    for i, row in ipairs(finances:getForecast(farmId)) do
        local month = mod.TCCalendar.formatMonth(row.periodIndex)
        table.insert(result.months, { name = i == 1 and month .. " (rest)" or month, income = row.income, wages = row.wages,
            overheads = row.overheads, net = row.income - row.wages - row.overheads })
    end
    return result
end

function PlaceableOfficeBoard.getFinanceItems(farmId)
    local mod, contractor = getContractor()
    local items, write = newScreen("FINANCES")
    local data = mod ~= nil and contractor ~= nil and contractor.Finances ~= nil and read(PlaceableOfficeBoard.getFinances, farmId) or nil
    if data == nil then
        write(mod == nil and "Needs The Contractor mod" or "No figures yet", 0, 0, 0.040, 0.9, 0.5, "white")
        return items
    end
    write("Balance " .. money(data.balance), 0.472, 0.437, 0.038, 0.45, 1, data.balance < 0 and "red" or "white")

    write("Unpaid invoices", -0.465, 0.318, 0.030, 0.40, 0, "yellow")
    local total = 0
    for i, invoice in ipairs(data.invoices) do
        total = total + invoice.amount
        if i <= PlaceableOfficeBoard.INVOICES then
            local y = 0.318 - i * 0.058
            write(invoice.title, -0.465, y, 0.028, 0.480, 0, "white")
            write(invoice.due, 0.040, y, 0.026, 0.230, 0, invoice.isLate and "red" or "grey")
            write(money(invoice.amount), 0.465, y, 0.028, 0.180, 1, "white")
        end
    end
    if #data.invoices == 0 then
        write("No unpaid invoices", -0.465, 0.260, 0.028, 0.480, 0, "grey")
    else
        write(money(total), 0.465, 0.318, 0.030, 0.25, 1, "yellow")
    end
    local more = #data.invoices - PlaceableOfficeBoard.INVOICES
    if more > 0 then
        write(string.format("and %d more", more), -0.465, 0.036, 0.022, 0.30, 0, "grey")
    end

    write(string.format("This year (Year %d)", data.yearNumber or 1), -0.465, -0.045, 0.030, 0.40, 0, "yellow")
    for i, row in ipairs(data.year) do
        local y = -0.050 - i * 0.058
        write(row[1], -0.465, y, 0.026, 0.265, 0, "grey")
        write(money(row[2]), -0.040, y, 0.026, 0.155, 1, "white")
    end

    write("Cash flow", 0.025, -0.045, 0.030, 0.40, 0, "yellow")
    for i, row in ipairs(data.cash) do
        local y = -0.050 - i * 0.050
        write(row[1], 0.025, y, 0.026, 0.265, 0, "grey")
        write(money(row[2]), 0.465, y, 0.026, 0.170, 1, row[3] and "red" or "white")
    end
    for _, column in ipairs({ { "In", 0.225 }, { "Wages", 0.305 }, { "Overheads", 0.385 }, { "Net", 0.465 } }) do
        write(column[1], column[2], -0.315, 0.020, 0.075, 1, "yellow")
    end
    for i, month in ipairs(data.months) do
        local y = -0.315 - i * 0.048
        write(month.name, 0.025, y, 0.022, 0.120, 0, "grey")
        write(money(month.income), 0.225, y, 0.022, 0.075, 1, "white")
        write(money(month.wages), 0.305, y, 0.022, 0.075, 1, "white")
        write(money(month.overheads), 0.385, y, 0.022, 0.075, 1, "white")
        write(money(month.net), 0.465, y, 0.022, 0.075, 1, month.net < 0 and "red" or "green")
    end
    return items
end

-- An overhead's name. The Contractor's own text, in the player's language, or
-- else English from this list.
PlaceableOfficeBoard.OVERHEADS = {
    employersLiability = "Employer's liability insurance",
    publicLiability = "Public liability insurance",
    tradeAssociation = "Agricultural Contractors' Association",
    legalExpenses = "Legal expenses insurance",
    healthSafety = "Health & safety programme",
    machineryInsurance = "Machinery insurance"
}
local function getOverheadName(mod, key)
    local modName = mod.TheContractor ~= nil and mod.TheContractor.modName or "FS25_TheContractor"
    for _, try in ipairs({ function() return mod.g_i18n:getText(key) end, function() return g_i18n:getText(key, modName) end }) do
        local ok, text = pcall(try)
        if ok and type(text) == "string" and text ~= "" and string.find(text, key, 1, true) == nil then
            return text
        end
    end
    local short = string.gsub(key, "^tc_overhead_", "")
    return PlaceableOfficeBoard.OVERHEADS[short] or short
end

-- The overheads, each with its status, billing, price a year and next charge.
function PlaceableOfficeBoard.getOverheads(farmId)
    local mod, contractor = getContractor()
    local overheads, class = contractor.Overheads, mod.TheContractorOverheads
    local rows = {}
    for _, definition in ipairs(overheads:getDefinitions()) do
        local state = overheads:getState(farmId, definition.key)
        local row = { name = getOverheadName(mod, definition.l10nKey), billing = "-", nextCharge = "-" }
        if state == nil or not state.enabled then
            row.status, row.colour = definition.mandatory and "Not needed" or "Not taken", "grey"
            row.price = class.getChargeAmount(overheads:getAnnualCost(farmId, definition), class.BILLING.ANNUAL)
            row.isOff = true
        else
            row.billing = state.billing == class.BILLING.ANNUAL and "Annual" or "Monthly"
            row.price = state.termCost
            if state.cancelled then
                row.status, row.colour = "Cancelled", "red"
            elseif not overheads:willRenew(farmId, definition, state) then
                row.status, row.colour = "Lapsing", "red"
            else
                row.status, row.colour = definition.mandatory and "Mandatory" or "Active", definition.mandatory and "yellow" or "green"
            end
            local period, amount = overheads:getNextCharge(farmId, definition, state)
            if period ~= nil then
                row.nextCharge = string.format("%s, %s", money(amount), mod.TCCalendar.formatMonth(period))
            end
        end
        table.insert(rows, row)
    end
    local stats = contractor.Finances:getYearStats(farmId)
    local nextMonth = overheads:getForecastForPeriod(farmId, mod.TCCalendar.getPeriodIndex() + 1)
    return { rows = rows, note = string.format("Paid this year: %s   |   Due next month: %s", money((stats.overheads or 0) + (stats.disposal or 0)), money(nextMonth)) }
end

function PlaceableOfficeBoard.getOverheadItems(farmId, page)
    local mod, contractor = getContractor()
    local items, write = newScreen("OVERHEADS")
    local data = mod ~= nil and contractor ~= nil and contractor.Overheads ~= nil and read(PlaceableOfficeBoard.getOverheads, farmId) or nil
    if data == nil then
        write(mod == nil and "Needs The Contractor mod" or "No figures yet", 0, 0, 0.040, 0.9, 0.5, "white")
        return items, 1
    end
    local rows, pages = getPage(data.rows, page, write)
    write("Overhead", -0.472, 0.340, 0.026, 0.3, 0, "yellow")
    write("Status", -0.090, 0.340, 0.026, 0.13, 0, "yellow")
    write("Billing", 0.055, 0.340, 0.026, 0.12, 0, "yellow")
    write("Price a year", 0.282, 0.340, 0.026, 0.13, 1, "yellow")
    write("Next charge", 0.472, 0.340, 0.026, 0.17, 1, "yellow")
    for i, row in ipairs(rows) do
        local y = 0.340 - i * 0.0735
        write(row.name, -0.472, y, 0.030, 0.370, 0, row.isOff and "grey" or "white")
        write(row.status, -0.090, y, 0.028, 0.135, 0, row.colour)
        write(row.billing, 0.055, y, 0.028, 0.110, 0, row.isOff and "grey" or "white")
        write(money(row.price), 0.282, y, 0.028, 0.110, 1, row.isOff and "grey" or "white")
        write(row.nextCharge, 0.472, y, 0.028, 0.178, 1, row.isOff and "grey" or "white")
    end
    write(data.note, -0.472, -0.455, 0.030, 0.944, 0, "yellow")
    return items, pages
end

-- Drawing ------------------------------------------------------------------------

local function getLetterIndex(style)
    if style.index == nil then
        style.index = {}
        for i, letter in ipairs(style.letters) do
            style.index[letter[1]] = i
        end
    end
    return style.index
end

-- Splits a text into { shape or nil, width }, and its whole width.
local function measure(style, text)
    local index, line, width = getLetterIndex(style), {}, 0
    for letter in string.gmatch(text or "", "[%z\1-\127\194-\244][\128-\191]*") do
        local i = index[letter]
        local letterWidth = i ~= nil and style.letters[i][2] or PlaceableOfficeBoard.SPACE
        table.insert(line, { i, letterWidth })
        width = width + letterWidth
    end
    return line, width
end

-- Shrinks a long text a little, then cuts it.
local function fit(style, text, size, room)
    local line, width = measure(style, text)
    if width * size <= room then
        return line, width, size
    end
    local smallest = size * PlaceableOfficeBoard.SMALLEST
    if width * smallest <= room then
        return line, width, room / width
    end
    local dots, dotsWidth = measure(style, "...")
    while #line > 0 and (width + dotsWidth) * smallest > room do
        width = width - table.remove(line)[2]
    end
    for _, dot in ipairs(dots) do
        table.insert(line, dot)
    end
    return line, width + dotsWidth, smallest
end

-- Whether a turn has something to show: the lists need The Contractor, and
-- the workshop's also the damage mod.
local function hasTurn(layout)
    local mod, contractor = getContractor()
    if layout == "home" then
        return true
    elseif mod == nil or contractor == nil then
        return false
    end
    return layout ~= "parts" or mod.TCADSStock ~= nil and read(mod.TCADSStock.isAvailable) == true
end

-- Moves a screen that takes turns on to its next list.
local function takeTurn(self, board)
    board.shownMs = 0
    local layout = "home"
    for _ = 1, #board.turns do
        board.turn = board.turn % #board.turns + 1
        if hasTurn(board.turns[board.turn]) then
            layout = board.turns[board.turn]
            break
        end
    end
    if layout == board.layout then
        return
    end
    board.layout, board.page = layout, 0
    setVisibility(board.root, layout ~= "home")
    if layout ~= "home" then
        local filename = Utils.getFilename("images/art/" .. PlaceableOfficeBoard.PICTURES[layout] .. ".dds", self.baseDirectory)
        setMaterial(board.picture, setMaterialDiffuseMapFromFile(board.pictureMaterial, filename, true, true, false), 0)
    end
end

function PlaceableOfficeBoard:updateOfficeBoard(board)
    if board.turns ~= nil then
        if board.shownMs >= board.turnMs then
            takeTurn(self, board)
        end
        if board.layout == "home" then
            return
        end
    end
    local farmId = self:getOwnerFarmId()
    if self.propertyState == PlaceablePropertyState.CONSTRUCTION_PREVIEW or farmId == nil or farmId == 0 then
        farmId = g_currentMission:getFarmId()
    end
    local items, pages
    if board.layout == "jobs" then
        items, pages = PlaceableOfficeBoard.getJobItems(farmId), 1
    elseif board.layout == "notes" then
        items, pages = PlaceableOfficeBoard.getNoteItems(farmId, board.width, board.height), 1
    elseif board.layout == "jobList" then
        items, pages = PlaceableOfficeBoard.getJobListItems(farmId, board.page)
    elseif board.layout == "finances" then
        items, pages = PlaceableOfficeBoard.getFinanceItems(farmId), 1
    elseif board.layout == "overheads" then
        items, pages = PlaceableOfficeBoard.getOverheadItems(farmId, board.page)
    else
        items, pages = PlaceableOfficeBoard.getStockItems(board.layout, farmId, board.page)
    end
    board.page = (board.page + 1) % pages

    local parts = {}
    for _, item in ipairs(items) do
        table.insert(parts, string.format("%s|%.2f|%.3f|%.3f|%s", item.text or "", item.bar or 0, item.x, item.y, item.colour))
    end
    local signature = table.concat(parts, "\n")
    if signature == board.signature then
        return
    end
    board.signature = signature
    for _, node in ipairs(board.nodes) do
        delete(node)
    end
    board.nodes = {}

    local shapes, style = getChildAt(board.overlay, 0), board.style
    local numColours = 0
    for _ in pairs(style.colours) do
        numColours = numColours + 1
    end
    local function add(item, index, x, y, z, width, height)
        z = item.z or z
        if item.tilt ~= nil then   -- turned with its note, round the note's middle
            local c, s, dx, dy = math.cos(item.tilt), math.sin(item.tilt), x - item.cx, y - item.cy
            x, y = item.cx + dx * c - dy * s, item.cy + dx * s + dy * c
        end
        local node = clone(getChildAt(shapes, index), false, false, false)
        link(board.root, node)
        setTranslation(node, x, y, z)
        if item.tilt ~= nil then
            setRotation(node, 0, 0, item.tilt)
        end
        setScale(node, width, height, 1)
        table.insert(board.nodes, node)
        return node
    end
    for i, item in ipairs(items) do
        local x, y, size, room = item.x * board.width, item.y * board.height, item.size * board.height, item.room * board.width
        if item.bar ~= nil then
            -- the squares are one metre, from their lower left corner
            add(item, style.colours[item.colour], x, y - size / 2, item.colour == "track" and 0 or 0.0008, room * item.bar, size)
        elseif item.pin then
            add(item, style.colours[item.colour], x, y, 0, 1, 1)
        else
            local material = getMaterial(getChildAt(shapes, style.colours[item.colour]), 0)
            local line, width, letterSize = fit(style, item.text, size, room)
            x = x - width * letterSize * item.align
            for _, letter in ipairs(line) do
                if letter[1] ~= nil then
                    setMaterial(add(item, numColours + letter[1] - 1, x, y - letterSize / 2, 0.0008, letterSize, letterSize), material, 0)
                end
                x = x + letter[2] * letterSize
            end
        end
    end
end
