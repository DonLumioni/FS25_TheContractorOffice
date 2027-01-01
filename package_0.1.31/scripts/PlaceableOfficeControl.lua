-- The wall screen of The Contractors Control Centre, a mod of its own. That mod reads
-- the fields and hands over a short version: three numbers, the next jobs and the
-- fields for a small map. This draws it, as one of the layouts of PlaceableOfficeBoard,
-- and gives whoever stands in front of the screen a key that opens the full view.
-- Without the Control Centre, or in multiplayer, which it doesn't do, the screen
-- shows The Contractor's own job list instead.
-- Smaller screens show one thing each: the field map, the next jobs, the harvest
-- ahead or what the fields still need. PAGES below names them all.
PlaceableOfficeControl = {}
PlaceableOfficeControl.REACH = 1.8          -- metres
PlaceableOfficeControl.READING_MS = 1500    -- how soon it looks again while the fields are being read
PlaceableOfficeControl.CELLS = 450          -- squares on the map; a farm with more points gets strips
PlaceableOfficeControl.STRIPS = 700         -- and a very big one gets one block for each field
PlaceableOfficeControl.COLOUR_FILE = "i3d/officeControlColours.i3d"
-- Squares in the file with the colours, in this order.
PlaceableOfficeControl.COLOURS = { ccBlack = 0, ccPanel = 1, ccRow = 2, ccLine = 3, ccWhite = 4, ccGrey = 5, ccGreen = 6, ccGold = 7, ccRed = 8, ccField = 9 }
PlaceableOfficeControl.LEVELS = { "ccRed", "ccGold", "ccGrey" }   -- do now, soon, can wait
-- The layouts, the size each is laid out in, and what shows without the Control Centre.
PlaceableOfficeControl.PAGES = {
    control = { width = 1920, height = 1080, instead = "jobList" },
    controlMap = { width = 1600, height = 1000, instead = "supplies", title = "FIELD MAP" },
    controlJobs = { width = 1600, height = 1000, instead = "jobList", title = "NEXT JOBS" },
    controlAhead = { width = 1600, height = 1000, instead = "parts", title = "HARVEST AHEAD (ha)" },
    controlHarvest = { width = 740, height = 1350, instead = "controlNone", title = "HARVEST AHEAD" },
    controlCare = { width = 740, height = 1350, instead = "controlNone", title = "FIELD CARE" }
}
PlaceableOfficeControl.CARE = { weeds = "Weeds", fertiliser = "Fertiliser", lime = "Lime", plough = "Ploughing", stones = "Stones", roll = "Rolling" }
PlaceableOfficeControl.CARE_TEXTS = { ok = "All good", off = "Switched off", pf = "See Precision Farming", unknown = "Not known" }
PlaceableOfficeControl.CAPITAL = 0.716      -- of a letter size, how tall a capital is
PlaceableOfficeControl.Z = { cover = 0.001, panel = 0.002, mark = 0.004, text = 0.006 }   -- metres in front of the glass

function PlaceableOfficeControl.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeControl.registerEventListeners(placeableType)
    for _, name in ipairs({ "onFinalizePlacement", "onDelete" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableOfficeControl)
    end
end

-- The Control Centre while it can show something, or nil.
function PlaceableOfficeControl.getCentre()
    local mod = FS25_TheContractorsControlCentre
    local centre = mod ~= nil and mod.ContractorsControlCentre or nil
    if centre == nil or centre.getGlance == nil or centre.openFromOffice == nil or not centre:canShow() then
        return nil
    end
    return centre
end

function PlaceableOfficeControl:onFinalizePlacement()
    if self.isClient and self.officeControlSwitch == nil then
        self.officeControlSwitch = OfficeSwitch.new(self, PlaceableOfficeControl.REACH, function()
            local centre = PlaceableOfficeControl.getCentre()
            return centre ~= nil and not centre.open and "Open the Control Centre" or nil
        end, function()
            local centre = PlaceableOfficeControl.getCentre()
            if centre ~= nil then
                centre:openFromOffice()
            end
        end)
    end
end

function PlaceableOfficeControl:onDelete()
    if self.officeControlSwitch ~= nil then
        self.officeControlSwitch:delete()
        self.officeControlSwitch = nil
    end
end

-- One point after another in the same row, as { x1, x2, z }.
local function getStrips(field)
    local rows, order = {}, {}
    for _, point in ipairs(field.points) do
        local key = math.floor(point.z * 20 + 0.5)
        if rows[key] == nil then
            rows[key] = {}
            table.insert(order, key)
        end
        table.insert(rows[key], point)
    end
    local strips = {}
    for _, key in ipairs(order) do
        table.sort(rows[key], function(a, b) return a.x < b.x end)
        local strip
        for _, point in ipairs(rows[key]) do
            if strip ~= nil and point.x - strip.x2 < field.stepX * 1.5 then
                strip.x2 = point.x
            else
                strip = { x1 = point.x, x2 = point.x, z = point.z }
                table.insert(strips, strip)
            end
        end
    end
    return strips
end

-- An empty page of this size: the list of items PlaceableOfficeBoard draws, and what fills it.
-- x and y go from the upper left corner of the page.
local function newPage(W, H)
    local Z, page = PlaceableOfficeControl.Z, { items = {} }
    function page.box(x1, y1, x2, y2, colour, z)
        table.insert(page.items, { bar = 1, x = x1 / W - 0.5, y = 0.5 - (y1 + y2) / 2 / H, size = (y2 - y1) / H, room = (x2 - x1) / W, colour = colour, z = z or Z.panel })
    end
    function page.getWidth(text, size)
        return PlaceableOfficeBoard.getTextWidth("screen", text) * size * PlaceableOfficeControl.CAPITAL
    end
    -- y is the middle of the capitals
    function page.write(text, x, y, size, room, align, colour)
        table.insert(page.items, { text = text, x = x / W - 0.5, y = 0.5 - y / H, size = size * PlaceableOfficeControl.CAPITAL / H, room = room / W, align = align, colour = colour, z = Z.text })
    end
    return page
end

-- The map: north is up, and it fills its frame. A farm with more points than cells gets strips.
local function drawMap(page, glance, left, top, right, bottom, cells)
    local box, write, getWidth, Z = page.box, page.write, page.getWidth, PlaceableOfficeControl.Z
    box(left, top, right, bottom, "ccPanel")
    local x = left + 30
    for _, entry in ipairs({ { "ccRed", "Do now" }, { "ccGold", "Soon" }, { "ccField", "No rush" } }) do
        box(x, bottom - 58, x + 34, bottom - 24, entry[1], Z.mark)
        write(entry[2], x + 48, bottom - 41, 38, 300, 0, "ccWhite")
        x = x + 48 + getWidth(entry[2], 38) + 45
    end
    local x1, z1, x2, z2, numPoints, numStrips = math.huge, math.huge, -math.huge, -math.huge, 0, 0
    for _, field in ipairs(glance.fields) do
        numPoints = numPoints + #field.points
        field.strips = getStrips(field)
        numStrips = numStrips + #field.strips
        field.x1, field.z1, field.x2, field.z2 = math.huge, math.huge, -math.huge, -math.huge
        for _, point in ipairs(field.points) do
            field.x1, field.x2 = math.min(field.x1, point.x - field.stepX / 2), math.max(field.x2, point.x + field.stepX / 2)
            field.z1, field.z2 = math.min(field.z1, point.z - field.stepZ / 2), math.max(field.z2, point.z + field.stepZ / 2)
        end
        x1, x2, z1, z2 = math.min(x1, field.x1), math.max(x2, field.x2), math.min(z1, field.z1), math.max(z2, field.z2)
    end
    if #glance.fields == 0 then
        write("No fields read", (left + right) / 2, 660, 50, 800, 0.5, "ccWhite")
        return
    end
    left, top, right, bottom = left + 20, top + 20, right - 20, bottom - 80
    local scale = math.min((right - left) / math.max(x2 - x1, 1), (bottom - top) / math.max(z2 - z1, 1))
    local ox, oz = (left + right - (x2 - x1) * scale) / 2 - x1 * scale, (top + bottom - (z2 - z1) * scale) / 2 - z1 * scale
    for _, field in ipairs(glance.fields) do
        local colour = field.level == 1 and "ccRed" or field.level == 2 and "ccGold" or "ccField"
        local dx, dz = field.stepX / 2, field.stepZ / 2
        local function patch(px1, pz1, px2, pz2, gap)
            px1, px2, pz1, pz2 = ox + px1 * scale, ox + px2 * scale, oz + pz1 * scale, oz + pz2 * scale
            gap = px2 - px1 > 12 and pz2 - pz1 > 12 and gap or 0
            box(px1 + gap, pz1 + gap, px2 - gap, pz2 - gap, colour, Z.mark)
        end
        if numPoints <= cells then
            for _, point in ipairs(field.points) do
                patch(point.x - dx, point.z - dz, point.x + dx, point.z + dz, 1.5)
            end
        elseif numStrips <= PlaceableOfficeControl.STRIPS then
            for _, strip in ipairs(field.strips) do
                patch(strip.x1 - dx, strip.z - dz, strip.x2 + dx, strip.z + dz, 0)
            end
        else
            patch(field.x1, field.z1, field.x2, field.z2, 0)
        end
        -- the number goes on the point nearest the field's middle, so it is on the field whatever its shape
        local mx, mz = 0, 0
        for _, point in ipairs(field.points) do
            mx, mz = mx + point.x / #field.points, mz + point.z / #field.points
        end
        local best, nearest = nil, math.huge
        for _, point in ipairs(field.points) do
            local distance = (point.x - mx) ^ 2 + (point.z - mz) ^ 2
            if distance < nearest then
                best, nearest = point, distance
            end
        end
        local size = math.min(44, 0.6 * scale * math.min(field.x2 - field.x1, field.z2 - field.z1))
        if size >= 18 and getWidth(field.id, size) < 0.7 * scale * (field.x2 - field.x1) then   -- else it would hide the colour
            local cx, cz, half = ox + best.x * scale, oz + best.z * scale, getWidth(field.id, size) / 2 + size * 0.2
            field.label = { cx - half, cz - size * 0.55, cx + half, cz + size * 0.55, cx, cz, size }
        else
            field.label = nil
        end
    end
    for _, field in ipairs(glance.fields) do
        local label = field.label
        if label ~= nil then
            box(label[1], label[2], label[3], label[4], "ccBlack", (Z.mark + Z.text) / 2)
            write(field.id, label[5], label[6], label[7], right - left, 0.5, "ccWhite")
        end
    end
end

-- The big wall screen.
local function drawWall(page, glance)
    local W, H, Z = PlaceableOfficeControl.PAGES.control.width, PlaceableOfficeControl.PAGES.control.height, PlaceableOfficeControl.Z
    local box, write, getWidth = page.box, page.write, page.getWidth
    box(50, 40, 126, 72, "ccGreen", Z.panel)
    box(61, 47, 81, 65, "ccBlack", Z.mark)
    box(88, 47, 115, 65, "ccBlack", Z.mark)
    write("CONTRACTORS", 150, 57, 46, 600, 0, "ccWhite")
    write("CONTROL CENTRE", 150 + getWidth("CONTRACTORS ", 46), 57, 46, 600, 0, "ccGreen")
    box(50, 100, 1870, 104, "ccLine", Z.panel)
    if glance == nil then
        write("Reading the fields...", W / 2, H / 2, 60, 1600, 0.5, "ccWhite")
        return
    end
    write(glance.month or "", 1870, 57, 46, 420, 1, "ccGrey")

    local function tile(x1, x2, number, first, second, colour)
        box(x1, 130, x2, 330, "ccPanel")
        box(x1, 130, x1 + 12, 330, colour, Z.mark)
        write(tostring(number), x1 + 45, 230, 146, 250, 0, colour)
        local x = x1 + 80 + math.min(getWidth(tostring(number), 146), 250)
        write(first, x, 203, 44, x2 - x - 15, 0, "ccWhite")
        write(second, x, 257, 44, x2 - x - 15, 0, "ccWhite")
    end
    tile(50, 640, glance.now, glance.now == 1 and "job to" or "jobs to", "do now", "ccRed")
    tile(665, 1255, glance.soon, glance.soon == 1 and "job" or "jobs", "soon", "ccGold")
    tile(1280, 1870, glance.ready, "ready to", "harvest", "ccGreen")

    write("NEXT JOBS", 50, 398, 46, 420, 0, "ccGreen")
    write("by field", 80 + getWidth("NEXT JOBS", 46), 398, 46, 400, 0, "ccGrey")
    for i, job in ipairs(glance.jobs) do
        local y, colour = 440 + (i - 1) * 120, PlaceableOfficeControl.LEVELS[job.level] or "ccGrey"
        box(50, y, 960, y + 108, "ccRow")
        box(50, y, 64, y + 108, colour, Z.mark)
        write(job.field, 90, y + 54, 58, 110, 0, colour)
        write(job.text, 215, y + 54, 58, 725, 0, "ccWhite")
    end
    if #glance.jobs == 0 then
        write("No jobs on your fields", 505, 700, 54, 880, 0.5, "ccWhite")
    end
    drawMap(page, glance, 990, 355, 1870, 1030, PlaceableOfficeControl.CELLS)
end

-- A bar for each of the next twelve months, as high as the hectares that ripen in it.
local function drawMonths(page, ahead, left, top, right, bottom, size)
    local box, write, Z = page.box, page.write, PlaceableOfficeControl.Z
    if not ahead.forecast then
        write("Needs seasonal growth", (left + right) / 2, (top + bottom) / 2, size * 1.3, right - left, 0.5, "ccGrey")
        return
    end
    local most, step, base = 0, (right - left) / 12, bottom - size * 1.6
    for _, area in ipairs(ahead.load) do
        most = math.max(most, area)
    end
    for i, area in ipairs(ahead.load) do
        local x, height = left + (i - 1) * step, 3
        if area > 0 then
            height = math.max(6, (base - top - size * 1.4) * area / most)
            write(string.format(area >= 9.5 and "%.0f" or "%.1f", area), x + step / 2, base - height - size * 0.65, size, step * 1.1, 0.5, "ccWhite")
        end
        box(x + step * 0.06, base - height, x + step * 0.94, base, area > 0 and "ccGreen" or "ccLine", Z.mark)
        local name = ahead.months[i] or ""
        if step < 90 then   -- only its first letter, which can be more than one byte
            name = string.match(name, "^[%z\1-\127\194-\244][\128-\191]*") or ""
        end
        write(name, x + step / 2, bottom - size * 0.6, size, step * 0.95, 0.5, i == 1 and "ccGreen" or "ccGrey")
    end
    if most == 0 then
        write("Nothing to harvest", (left + right) / 2, (top + base) / 2, size * 1.3, right - left, 0.5, "ccWhite")
    end
end

local DRAW = {}

function DRAW.controlMap(page, glance, W, H, top)
    drawMap(page, glance, 40, top, W - 40, H - 30, 0)   -- strips: the wall screen beside it has the squares
end

function DRAW.controlJobs(page, glance, W, H, top)
    local step = (H - 20 - top) / 6
    for i, job in ipairs(glance.list) do
        local y, colour = top + (i - 1) * step, PlaceableOfficeControl.LEVELS[job.level] or "ccGrey"
        page.box(40, y, W - 40, y + step - 14, "ccRow")
        page.box(40, y, 56, y + step - 14, colour, PlaceableOfficeControl.Z.mark)
        local middle = y + (step - 14) / 2
        page.write(job.field, 85, middle, 66, 150, 0, colour)
        page.write(job.text, 250, middle, 66, 960, 0, "ccWhite")
        page.write(job.level == 1 and "Do now" or job.level == 2 and "Soon" or "Can wait", W - 70, middle, 58, 290, 1, colour)
    end
    if #glance.list == 0 then
        page.write("No jobs on your fields", W / 2, H / 2, 66, W - 100, 0.5, "ccWhite")
    end
end

function DRAW.controlAhead(page, glance, W, H, top)
    drawMonths(page, glance.ahead, 40, top, W - 40, H - 20, 46)
end

function DRAW.controlHarvest(page, glance, W, H, top)
    drawMonths(page, glance.ahead, 30, top, W - 30, 640, 34)
    for i, crop in ipairs(glance.ahead.crops) do
        local y, colour = 665 + (i - 1) * 134, crop.now and "ccGreen" or "ccGrey"
        page.box(30, y, W - 30, y + 122, "ccRow")
        page.box(30, y, 42, y + 122, colour, PlaceableOfficeControl.Z.mark)
        page.write(crop.field, 62, y + 61, 52, 105, 0, colour)
        page.write(crop.crop, 180, y + 61, 52, 350, 0, "ccWhite")
        page.write(crop.when, W - 50, y + 61, 48, 145, 1, colour)
    end
end

function DRAW.controlCare(page, glance, W, H, top)
    local step = (H - 20 - top) / 6
    for i, care in ipairs(glance.care) do
        local y = top + (i - 1) * step
        local colour = care.state == "need" and "ccGold" or care.state == "ok" and "ccGreen" or "ccGrey"
        local text = PlaceableOfficeControl.CARE_TEXTS[care.state] or ""
        if care.state == "need" then
            text = string.format(care.count == 1 and "%d field" or "%d fields", care.count)
            if not care.about and care.area >= 0.05 then
                text = text .. string.format(", %.1f ha", care.area)
            end
        end
        page.box(30, y, W - 30, y + step - 16, "ccPanel")
        page.box(30, y, 44, y + step - 16, colour, PlaceableOfficeControl.Z.mark)
        page.write(PlaceableOfficeControl.CARE[care.key] or care.key, 75, y + step * 0.29, 60, W - 130, 0, "ccWhite")
        page.write(text, 75, y + step * 0.64, 48, W - 130, 0, colour)
    end
end

-- The items for one of the layouts, or nil when the Control Centre is an older one without it.
function PlaceableOfficeControl.getItems(glance, layout)
    local kind = PlaceableOfficeControl.PAGES[layout]
    local W, H, Z = kind.width, kind.height, PlaceableOfficeControl.Z
    local page = newPage(W, H)
    if layout == "control" then
        drawWall(page, glance)
        return page.items
    end
    if glance ~= nil and (glance.list == nil or glance.ahead == nil or glance.care == nil) then
        return nil
    end
    page.box(0, 0, W, H, "ccBlack", Z.cover)   -- the desk's monitors have a picture of their own
    local size, left = W < 1000 and 54 or 66, W < 1000 and 30 or 40
    local wide = size * 1.2
    page.box(left, 34, left + wide, 34 + size * 0.52, "ccGreen")
    page.box(left + size * 0.18, 34 + size * 0.12, left + size * 0.52, 34 + size * 0.40, "ccBlack", Z.mark)
    page.box(left + size * 0.64, 34 + size * 0.12, left + size * 1.02, 34 + size * 0.40, "ccBlack", Z.mark)
    page.write(kind.title, left + size * 1.55, 34 + size * 0.26, size * 0.82, W - 2 * left - size * 1.6, 0, "ccWhite")
    page.box(left, 34 + size * 0.95, W - left, 38 + size * 0.95, "ccLine")
    if glance == nil then
        page.write("Reading the fields...", W / 2, H / 2, size * 0.85, W - 2 * left, 0.5, "ccWhite")
    else
        DRAW[layout](page, glance, W, H, 34 + size * 1.25)
    end
    return page.items
end

-- A side screen without the Control Centre: The Contractor has no list in this shape.
function PlaceableOfficeControl.getNoItems()
    local page = newPage(740, 1350)
    page.write("Works with", 370, 600, 50, 660, 0.5, "white")
    page.write("The Contractors", 370, 680, 50, 660, 0.5, "white")
    page.write("Control Centre", 370, 760, 50, 660, 0.5, "white")
    return page.items
end
