-- The staff planner and the clocking-in machine ------------------------------------

-- The Contractor's word for a status, in the player's language.
local function getStatusText(mod, status)
    local key = "tc_staff_status_" .. tostring(status)
    for _, try in ipairs({ function() return mod.g_i18n:getText(key) end, function() return g_i18n:getText(key, mod.TheContractor.modName) end }) do
        local ok, text = pcall(try)
        if ok and type(text) == "string" and text ~= "" and string.find(text, key, 1, true) == nil then
            return text
        end
    end
    return tostring(status)
end

-- Everyone on the farm's books, agency temps too: { worker, name, status, place }...
-- status is what The Contractor's Staff tab says, place where their job is.
function PlaceableOfficeBoard.getStaff(farmId)
    local mod, contractor = getContractor()
    local places = {}
    for _, job in ipairs(contractor.Jobs:getAllJobs(farmId)) do
        if job.state == mod.TheContractorJob.STATE.ALLOCATED or job.state == mod.TheContractorJob.STATE.IN_PROGRESS then
            for _, id in ipairs(job:getCrewAndObserverIds()) do
                places[id] = PlaceableOfficeBoard.getPlace(job)
            end
        end
    end
    local staff = {}
    for _, worker in ipairs(contractor.Staff:getRoster(farmId)) do
        local status = mod.TheContractorWorkingHours.getDisplayStatus(worker)
        table.insert(staff, { worker = worker, name = tostring(mod.TheContractorStaff.getListName(worker)), status = status,
            text = getStatusText(mod, status), place = places[worker.id] })
    end
    table.sort(staff, function(a, b)
        if a.name ~= b.name then
            return a.name < b.name
        end
        return (a.worker.id or 0) < (b.worker.id or 0)
    end)
    return staff
end

-- The planner, in metres from the middle of its face, as its picture is drawn.
PlaceableOfficeBoard.PLANNER = { days = 14, rows = 10, left = -0.570, column = 0.1064, top = 0.355, row = 0.078, names = -0.930, legend = -0.490 }
PlaceableOfficeBoard.PLANS = {
    { key = "holiday", text = "Holiday", colour = "noteBlue", ink = "black" }, { key = "training", text = "Training", colour = "noteOrange", ink = "black" },
    { key = "sick", text = "Off sick", colour = "red", ink = "white" }, { key = "job", text = "On a job", colour = "noteGreen", ink = "black" },
    { key = "inWorkshop", text = "Workshop", colour = "noteYellow", ink = "black" }
}
-- What The Contractor's statuses count as today. Nobody knows ahead who will be
-- sick or which job they are on, so those only show for today.
PlaceableOfficeBoard.TODAY = { sick = "sick", holiday = "holiday", training = "training", inWorkshop = "inWorkshop",
    assigned = "job", observing = "job", driving = "job", cooldown = "job", atShow = "job" }

-- What somebody has on, day by day from today: a plan's key or false.
function PlaceableOfficeBoard.getPlan(person, today, days)
    local mod = getContractor()
    local worker, plan = person.worker, {}
    for i = 1, days do
        local day = today + i - 1
        local key = i == 1 and PlaceableOfficeBoard.TODAY[person.status] or false
        if not key and worker:isHolidayOn(day) then
            key = "holiday"
        elseif not key and mod.TheContractorHolidays.isTrainingOn(worker, day) then
            key = "training"
        end
        plan[i] = key
    end
    return plan
end

function PlaceableOfficeBoard.getPlannerItems(farmId, width, height, page)
    local mod, contractor = getContractor()
    local at, items = PlaceableOfficeBoard.PLANNER, {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x / width, y = y / height, size = size / height, room = room / width, align = align, colour = colour, z = 0.0036 })
    end
    local function bar(x, y, room, size, colour)
        table.insert(items, { bar = 1, x = x / width, y = y / height, size = size / height, room = room / width, colour = colour, z = 0.0018 })
    end
    local staff = mod ~= nil and contractor ~= nil and contractor.Staff ~= nil and read(PlaceableOfficeBoard.getStaff, farmId) or nil
    if staff == nil or #staff == 0 then
        write(mod == nil and "Needs The Contractor mod" or staff == nil and "No staff list yet" or "Nobody hired yet", 0, 0, 0.045, 1.4, 0.5, "blue")
        return items, 1
    end
    local today = g_currentMission.environment.currentMonotonicDay
    write(read(function() return mod.TCCalendar.formatPeriodIndex(mod.TCCalendar.getPeriodIndex()) end) or "", 0.915, 0.492, 0.042, 0.80, 1, "white")
    for i = 1, at.days do
        local text = i == 1 and "Today" or read(mod.TCCalendar.formatDayShort, today + i - 1) or ""
        write(text, at.left + (i - 0.5) * at.column, at.top + 0.032, i == 1 and 0.021 or 0.018, at.column - 0.010, 0.5, i == 1 and "red" or "black")
    end
    local pages = math.ceil(#staff / at.rows)
    page = page % pages
    for k = 1, at.rows do
        local person = staff[page * at.rows + k]
        if person ~= nil then
            local y = at.top - (k - 0.5) * at.row
            write(person.name, at.names, y, 0.027, at.left - at.names - 0.015, 0, "black")
            local plan, first = read(PlaceableOfficeBoard.getPlan, person, today, at.days) or {}, 1
            while first <= #plan do
                local last = first
                while plan[last + 1] ~= nil and plan[last + 1] == plan[first] do
                    last = last + 1
                end
                for _, kind in ipairs(PlaceableOfficeBoard.PLANS) do
                    if kind.key == plan[first] then
                        local x, room = at.left + (first - 1) * at.column + 0.005, (last - first + 1) * at.column - 0.010
                        bar(x, y, room, 0.052, kind.colour)
                        write(kind.key == "job" and person.place or kind.text, x + room / 2, y, 0.021, room - 0.008, 0.5, kind.ink)
                    end
                end
                first = last + 1
            end
        end
    end
    for i, kind in ipairs(PlaceableOfficeBoard.PLANS) do
        local x = at.names + (i - 1) * 0.300
        bar(x, at.legend, 0.050, 0.038, kind.colour)
        write(kind.text, x + 0.065, at.legend, 0.026, 0.220, 0, "black")
    end
    if pages > 1 then
        write(string.format("Page %d of %d", page + 1, pages), 0.925, at.legend, 0.022, 0.30, 1, "blue")
    end
    return items, pages
end

-- Not on the farm: their card is in the rack marked OUT.
PlaceableOfficeBoard.OUT = { sick = true, holiday = true, training = true, atShow = true, atHome = true, comingIn = true }
PlaceableOfficeBoard.CLOCK_ROWS = 5
PlaceableOfficeBoard.CLOCK_PAGE_MS = 6000

-- One page out of a list; the page follows the time, so that the clock can be
-- written again more often than its pages turn.
local function getTimedPage(rows, perPage)
    local pages = math.max(math.ceil(#rows / perPage), 1)
    local page = math.floor((g_time or 0) / PlaceableOfficeBoard.CLOCK_PAGE_MS) % pages
    local shown = {}
    for i = 1, perPage do
        table.insert(shown, rows[page * perPage + i])
    end
    return shown
end

-- The screen of the machine: the time, and where everyone is.
function PlaceableOfficeBoard.getClockItems(farmId)
    local mod, contractor = getContractor()
    local items = {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x, y = y, size = size, room = room, align = align, colour = colour })
    end
    local minutes = math.floor((g_currentMission.environment.dayTime or 0) / 60000) % 1440
    write(string.format("%02d:%02d", math.floor(minutes / 60), minutes % 60), 0, 0.345, 0.200, 0.9, 0.5, "yellow")
    table.insert(items, { bar = 1, x = -0.45, y = 0.200, size = 0.008, room = 0.90, colour = "green" })
    local staff = mod ~= nil and contractor ~= nil and contractor.Staff ~= nil and read(PlaceableOfficeBoard.getStaff, farmId) or nil
    if staff == nil or #staff == 0 then
        write(mod == nil and "Needs The Contractor" or "No staff yet", 0, -0.12, 0.070, 0.9, 0.5, "white")
        return items
    end
    for i, person in ipairs(getTimedPage(staff, PlaceableOfficeBoard.CLOCK_ROWS)) do
        local y = 0.115 - (i - 1) * 0.130
        local isOut = PlaceableOfficeBoard.OUT[person.status]
        write(person.name, -0.45, y, 0.068, 0.48, 0, "white")
        write(person.place or person.text, 0.45, y, 0.062, 0.38, 1, isOut and "grey" or person.status == "idle" and "yellow" or "green")
    end
    return items
end

-- The time cards in the two racks, in metres from between them.
PlaceableOfficeBoard.CARDS = { columns = 2, rows = 4, rack = 0.44, step = 0.14, top = 0.252, down = 0.165, width = 0.108, height = 0.128, head = 0.032 }
function PlaceableOfficeBoard.getCardItems(farmId, width, height)
    local mod, contractor = getContractor()
    local at, items = PlaceableOfficeBoard.CARDS, {}
    local function add(item, x, y, room, size)
        item.x, item.y, item.room, item.size = x / width, y / height, room / width, size / height
        table.insert(items, item)
    end
    local staff = mod ~= nil and contractor ~= nil and contractor.Staff ~= nil and read(PlaceableOfficeBoard.getStaff, farmId) or {}
    local racks = { {}, {} }
    for _, person in ipairs(staff) do
        table.insert(racks[PlaceableOfficeBoard.OUT[person.status] and 2 or 1], person)
    end
    for r, people in ipairs(racks) do
        for i, person in ipairs(getTimedPage(people, at.columns * at.rows)) do
            local column, row = (i - 1) % at.columns, math.floor((i - 1) / at.columns)
            local x = (r == 1 and -1 or 1) * at.rack + (column - (at.columns - 1) / 2) * at.step
            local y = at.top - row * at.down
            add({ bar = 1, colour = "noteWhite", z = 0 }, x - at.width / 2, y, at.width, at.height)
            add({ bar = 1, colour = "red", z = 0.0018 }, x - at.width / 2, y + (at.height - at.head) / 2, at.width, at.head)
            add({ text = string.match(person.name, "^%S+") or person.name, align = 0.5, colour = "white", z = 0.0036 }, x, y + (at.height - at.head) / 2, at.width - 0.008, 0.019)
            for line = 1, 3 do
                add({ bar = 1, colour = "noteLine", z = 0.0018 }, x - at.width / 2 + 0.008, y + 0.032 - line * 0.017, at.width - 0.016, 0.0014)
            end
        end
    end
    return items
end

