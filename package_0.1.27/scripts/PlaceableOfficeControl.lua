-- The wall screen of The Contractors Control Centre, a mod of its own. That mod reads
-- the fields and hands over a short version: three numbers, the next jobs and the
-- fields for a small map. This draws it, as one of the layouts of PlaceableOfficeBoard,
-- and gives whoever stands in front of the screen a key that opens the full view.
-- Without the Control Centre, or in multiplayer, which it doesn't do, the screen
-- shows The Contractor's own job list instead.
PlaceableOfficeControl = {}
PlaceableOfficeControl.REACH = 1.8          -- metres
PlaceableOfficeControl.READING_MS = 1500    -- how soon it looks again while the fields are being read
PlaceableOfficeControl.CELLS = 450          -- squares on the map; a farm with more points gets strips
PlaceableOfficeControl.STRIPS = 700         -- and a very big one gets one block for each field
PlaceableOfficeControl.COLOUR_FILE = "i3d/officeControlColours.i3d"
-- Squares in the file with the colours, in this order.
PlaceableOfficeControl.COLOURS = { ccBlack = 0, ccPanel = 1, ccRow = 2, ccLine = 3, ccWhite = 4, ccGrey = 5, ccGreen = 6, ccGold = 7, ccRed = 8, ccField = 9 }
PlaceableOfficeControl.LEVELS = { "ccRed", "ccGold", "ccGrey" }   -- do now, soon, can wait
PlaceableOfficeControl.WIDTH, PlaceableOfficeControl.HEIGHT = 1920, 1080   -- the page is laid out in these
PlaceableOfficeControl.CAPITAL = 0.716      -- of a letter size, how tall a capital is
PlaceableOfficeControl.Z = { panel = 0.002, mark = 0.004, text = 0.006 }   -- metres in front of the glass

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

-- The page, as the items PlaceableOfficeBoard draws.
function PlaceableOfficeControl.getItems(glance)
    local W, H, Z = PlaceableOfficeControl.WIDTH, PlaceableOfficeControl.HEIGHT, PlaceableOfficeControl.Z
    local items = {}
    -- x and y from the upper left corner of the page
    local function box(x1, y1, x2, y2, colour, z)
        table.insert(items, { bar = 1, x = x1 / W - 0.5, y = 0.5 - (y1 + y2) / 2 / H, size = (y2 - y1) / H, room = (x2 - x1) / W, colour = colour, z = z or Z.panel })
    end
    local function getWidth(text, size)
        return PlaceableOfficeBoard.getTextWidth("screen", text) * size * PlaceableOfficeControl.CAPITAL
    end
    -- y is the middle of the capitals
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x / W - 0.5, y = 0.5 - y / H, size = size * PlaceableOfficeControl.CAPITAL / H, room = room / W, align = align, colour = colour, z = Z.text })
    end

    box(50, 40, 126, 72, "ccGreen", Z.panel)
    box(61, 47, 81, 65, "ccBlack", Z.mark)
    box(88, 47, 115, 65, "ccBlack", Z.mark)
    write("CONTRACTORS", 150, 57, 46, 600, 0, "ccWhite")
    write("CONTROL CENTRE", 150 + getWidth("CONTRACTORS ", 46), 57, 46, 600, 0, "ccGreen")
    box(50, 100, 1870, 104, "ccLine", Z.panel)
    if glance == nil then
        write("Reading the fields...", W / 2, H / 2, 60, 1600, 0.5, "ccWhite")
        return items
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

    -- the map: north is up, and it fills its frame
    local left, top, right, bottom = 990, 355, 1870, 1030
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
        return items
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
        if numPoints <= PlaceableOfficeControl.CELLS then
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
            write(field.id, label[5], label[6], label[7], W, 0.5, "ccWhite")
        end
    end
    return items
end
