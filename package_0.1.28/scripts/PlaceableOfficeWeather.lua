-- Shows the game's own weather forecast on a screen. The pictures and
-- letters are shapes in i3d/officeWeather.i3d.
--
-- Each day's weather is read from the forecast's weather spells
-- (weather.forecastItems), the ones the game's calendar uses, which the
-- server sends to every player. The day's temperatures come from
-- weather.forecast:getDailyForecast.
PlaceableOfficeWeather = {}
PlaceableOfficeWeather.OVERLAY = "i3d/officeWeather.i3d"
-- The order of the shapes in officeWeather.i3d; the letters come after them.
PlaceableOfficeWeather.SHAPES = { sun = 0, cloud = 1, darkCloud = 2, rain = 3, snow = 4, hail = 5, bolt = 6, fog = 7, twister = 8 }
PlaceableOfficeWeather.FIRST_LETTER = 9
PlaceableOfficeWeather.SPACE = 0.42      -- widths are in capital heights
PlaceableOfficeWeather.LETTERS = {
    { "!", 0.626 }, { "\"", 0.715 }, { "#", 1.149 }, { "$", 0.954 }, { "%", 1.374 }, { "&", 1.196 }, { "'", 0.420 }, { "(", 0.627 },
    { ")", 0.627 }, { "*", 0.717 }, { "+", 1.149 }, { ",", 0.521 }, { "-", 0.569 }, { ".", 0.521 }, { "/", 0.501 }, { "0", 0.954 },
    { "1", 0.954 }, { "2", 0.954 }, { "3", 0.954 }, { "4", 0.954 }, { "5", 0.954 }, { "6", 0.954 }, { "7", 0.954 }, { "8", 0.954 },
    { "9", 0.954 }, { ":", 0.549 }, { ";", 0.549 }, { "<", 1.149 }, { "=", 1.149 }, { ">", 1.149 }, { "?", 0.796 }, { "@", 1.372 },
    { "A", 1.062 }, { "B", 1.046 }, { "C", 1.007 }, { "D", 1.139 }, { "E", 0.937 }, { "F", 0.937 }, { "G", 1.126 }, { "H", 1.148 },
    { "I", 0.510 }, { "J", 0.510 }, { "K", 1.063 }, { "L", 0.874 }, { "M", 1.365 }, { "N", 1.148 }, { "O", 1.166 }, { "P", 1.005 },
    { "Q", 1.166 }, { "R", 1.056 }, { "S", 0.988 }, { "T", 0.936 }, { "U", 1.114 }, { "V", 1.062 }, { "W", 1.513 }, { "X", 1.058 },
    { "Y", 0.993 }, { "Z", 0.995 }, { "[", 0.627 }, { "\\", 0.501 }, { "]", 0.627 }, { "^", 1.149 }, { "_", 0.686 }, { "`", 0.686 },
    { "a", 0.926 }, { "b", 0.982 }, { "c", 0.813 }, { "d", 0.982 }, { "e", 0.930 }, { "f", 0.597 }, { "g", 0.982 }, { "h", 0.977 },
    { "i", 0.470 }, { "j", 0.470 }, { "k", 0.912 }, { "l", 0.470 }, { "m", 1.429 }, { "n", 0.977 }, { "o", 0.942 }, { "p", 0.982 },
    { "q", 0.982 }, { "r", 0.676 }, { "s", 0.816 }, { "t", 0.656 }, { "u", 0.977 }, { "v", 0.894 }, { "w", 1.267 }, { "x", 0.885 },
    { "y", 0.894 }, { "z", 0.798 }, { "{", 0.977 }, { "|", 0.501 }, { "}", 0.977 }, { "~", 1.149 }, { "°", 0.686 },
}
-- Pictures: shape, x, y and size, from back to front.
PlaceableOfficeWeather.PICTURES = {
    SUN = { { "sun", 0, 0, 1 } },
    PARTIALLY_CLOUDY = { { "sun", 0.14, 0.14, 0.72 }, { "cloud", -0.08, -0.12, 0.86 } },
    CLOUDY = { { "darkCloud", 0.14, 0.14, 0.72 }, { "cloud", -0.06, -0.08, 0.90 } },
    SHOWERS = { { "sun", 0.18, 0.24, 0.60 }, { "darkCloud", -0.04, 0.08, 0.86 }, { "rain", -0.04, -0.30, 0.86 } },
    RAIN = { { "darkCloud", 0, 0.12, 1 }, { "rain", 0, -0.30, 1 } },
    SNOW = { { "cloud", 0, 0.12, 1 }, { "snow", 0, -0.30, 1 } },
    HAIL = { { "darkCloud", 0, 0.12, 1 }, { "hail", 0, -0.30, 1 } },
    THUNDER = { { "darkCloud", 0, 0.12, 1 }, { "bolt", 0, -0.26, 1 } },
    FOG = { { "fog", 0, 0, 1 } },
    TWISTER = { { "darkCloud", 0, 0.20, 0.9 }, { "twister", 0, -0.24, 1 } }
}
PlaceableOfficeWeather.TEXTS = { SUN = "Sunny", PARTIALLY_CLOUDY = "Sunny spells", CLOUDY = "Cloudy", SHOWERS = "Showers", RAIN = "Rain", SNOW = "Snow", HAIL = "Hail", THUNDER = "Thunder", FOG = "Fog", TWISTER = "Tornado risk" }
-- What makes a day a wet one, the worst first.
PlaceableOfficeWeather.WET = { "TWISTER", "THUNDER", "HAIL", "SNOW", "RAIN" }
PlaceableOfficeWeather.MONTHS = { "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec" }
PlaceableOfficeWeather.LONG_MONTHS = { "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December" }
-- The parts of today on the weather screen: name, first and last hour.
PlaceableOfficeWeather.PARTS = { { "Morning", 6, 12 }, { "Afternoon", 12, 18 }, { "Evening", 18, 24 } }
PlaceableOfficeWeather.HOUR_MS = 3600000

function PlaceableOfficeWeather.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeWeather.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeWeather"
    schema:register(XMLValueType.NODE_INDEX, key .. "#root", "Node the forecast is drawn under")
    schema:register(XMLValueType.STRING, key .. "#layout", "strip (the next days, along the bottom of a picture) or board (today, on the whole screen)")
    schema:register(XMLValueType.STRING, key .. "#translation", "Middle of the area to draw in, x y z in metres")
    schema:register(XMLValueType.FLOAT, key .. "#width", "Width of the area", 1.2)
    schema:register(XMLValueType.FLOAT, key .. "#height", "Height of the area", 0.2)
end

function PlaceableOfficeWeather.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeWeather", PlaceableOfficeWeather.updateOfficeWeather)
    SpecializationUtil.registerFunction(placeableType, "onOfficeWeatherMinute", PlaceableOfficeWeather.onOfficeWeatherMinute)
end

function PlaceableOfficeWeather.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeWeather)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeWeather)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeWeather)
end

local function numbers(text)
    local values = {}
    for value in string.gmatch(text or "", "%S+") do
        table.insert(values, tonumber(value))
    end
    return values[1] or 0, values[2] or 0, values[3] or 0
end

function PlaceableOfficeWeather:onLoad(savegame)
    if not self.isClient then
        return
    end
    local parent = self.xmlFile:getValue("placeable.officeWeather#root", nil, self.components, self.i3dMappings)
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(PlaceableOfficeWeather.OVERLAY, self.baseDirectory), false, false)
    if parent == nil or overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the weather pictures")
        return
    end
    self.officeWeatherRequestId = requestId
    local root = createTransformGroup("weatherForecast")
    link(parent, root)
    setTranslation(root, numbers(self.xmlFile:getValue("placeable.officeWeather#translation")))
    self.officeWeather = { root = root, overlay = overlay, nodes = {},
        layout = self.xmlFile:getValue("placeable.officeWeather#layout") or "strip",
        width = self.xmlFile:getValue("placeable.officeWeather#width", 1.2),
        height = self.xmlFile:getValue("placeable.officeWeather#height", 0.2) }
    self:updateOfficeWeather()
end

function PlaceableOfficeWeather:onFinalizePlacement()
    if self.officeWeather == nil then
        return
    end
    for _, name in ipairs({ "HOUR_CHANGED", "WEATHER_CHANGED", "PLAYER_CREATED" }) do
        if MessageType[name] ~= nil then
            g_messageCenter:subscribe(MessageType[name], self.updateOfficeWeather, self)
        end
    end
    if MessageType.MINUTE_CHANGED ~= nil then
        g_messageCenter:subscribe(MessageType.MINUTE_CHANGED, self.onOfficeWeatherMinute, self)
    end
    self:updateOfficeWeather()
end

-- Every minute until the first forecast is up: it can arrive after the
-- building has loaded.
function PlaceableOfficeWeather:onOfficeWeatherMinute()
    if self.officeWeather ~= nil and self.officeWeather.signature == nil then
        self:updateOfficeWeather()
    end
end

function PlaceableOfficeWeather:onDelete()
    g_messageCenter:unsubscribeAll(self)
    if self.officeWeather ~= nil then
        delete(self.officeWeather.overlay)
        self.officeWeather = nil
    end
    if self.officeWeatherRequestId ~= nil then
        g_i3DManager:releaseSharedI3DFile(self.officeWeatherRequestId)
        self.officeWeatherRequestId = nil
    end
end

-- Reading the forecast -----------------------------------------------------------

-- The name of a weather type, such as "RAIN".
function PlaceableOfficeWeather.getTypeName(weatherType)
    if weatherType == nil or WeatherType == nil then
        return nil
    end
    for name in pairs(PlaceableOfficeWeather.TEXTS) do
        if WeatherType[name] ~= nil and WeatherType[name] == weatherType then
            return name
        end
    end
    if WeatherType.getName ~= nil then
        local ok, name = pcall(WeatherType.getName, weatherType)
        if ok and type(name) == "string" then
            name = string.upper(name)
            return PlaceableOfficeWeather.TEXTS[name] ~= nil and name or nil
        end
    end
    return nil
end

-- The forecast's spells of weather in order: start and finish in hours from
-- the start of today, and what it is.
function PlaceableOfficeWeather.getSpells(environment)
    local weather = environment.weather
    local spells = {}
    if weather == nil or type(weather.forecastItems) ~= "table" or weather.getWeatherObjectByIndex == nil then
        return spells
    end
    for _, item in ipairs(weather.forecastItems) do
        if item.startDay ~= nil and item.startDayTime ~= nil and item.duration ~= nil then
            local ok, object = pcall(weather.getWeatherObjectByIndex, weather, item.season, item.objectIndex)
            local name = ok and object ~= nil and PlaceableOfficeWeather.getTypeName(object.weatherType) or nil
            if name ~= nil then
                local start = (item.startDay - environment.currentMonotonicDay) * 24 + item.startDayTime / PlaceableOfficeWeather.HOUR_MS
                table.insert(spells, { from = start, to = start + item.duration / PlaceableOfficeWeather.HOUR_MS, name = name })
            end
        end
    end
    return spells
end

local function isWet(name)
    for _, wet in ipairs(PlaceableOfficeWeather.WET) do
        if name == wet then
            return true
        end
    end
    return false
end

-- One word for the weather between two hours: any real wet spell counts, and
-- rain for less than a third of the time is showers.
function PlaceableOfficeWeather.getName(spells, from, to)
    local hours = {}
    for _, spell in ipairs(spells) do
        local length = math.min(spell.to, to) - math.max(spell.from, from)
        if length > 0 then
            hours[spell.name] = (hours[spell.name] or 0) + length
        end
    end
    for _, name in ipairs(PlaceableOfficeWeather.WET) do
        if (hours[name] or 0) >= 1 then
            return (name == "RAIN" and hours[name] < (to - from) / 3) and "SHOWERS" or name
        end
    end
    local best = nil
    for name, length in pairs(hours) do
        if best == nil or length > hours[best] or (length == hours[best] and name < best) then
            best = name
        end
    end
    return best
end

-- A day's daylight weather, 6:00 to 21:00.
function PlaceableOfficeWeather.getDayName(spells, day)
    return PlaceableOfficeWeather.getName(spells, day * 24 + 6, day * 24 + 21)
end

-- The temperature as the player's settings show it.
local function formatTemperature(celsius)
    if type(celsius) ~= "number" or celsius ~= celsius or math.abs(celsius) > 200 then
        return nil
    end
    if g_i18n ~= nil and g_i18n.getTemperature ~= nil then
        local ok, value = pcall(g_i18n.getTemperature, g_i18n, celsius)
        if ok and type(value) == "number" then
            celsius = value
        end
    end
    return string.format("%d°", math.floor(celsius + 0.5))
end

-- The date the calendar gives: "Oct", or "Oct 2" when a month has more than
-- one day.
function PlaceableOfficeWeather.getDate(environment, day, months)
    local perPeriod = environment.daysPerPeriod or 1
    local index = (environment.currentDayInPeriod or 1) - 1 + day
    local period = ((environment.currentPeriod or 1) - 1 + math.floor(index / perPeriod)) % 12 + 1
    local isSouthern = environment.daylight ~= nil and (environment.daylight.latitude or 0) < 0
    local month = months[(period + 1 + (isSouthern and 6 or 0)) % 12 + 1]
    return perPeriod > 1 and string.format("%s %d", month, index % perPeriod + 1) or month
end

-- Today's temperature at an hour.
function PlaceableOfficeWeather.getTemperature(environment, hour)
    local updater = environment.weather.temperatureUpdater
    if updater ~= nil and updater.getTemperatureAtTime ~= nil then
        local ok, value = pcall(updater.getTemperatureAtTime, updater, hour * PlaceableOfficeWeather.HOUR_MS)
        if ok and type(value) == "number" and value == value and math.abs(value) < 200 then
            return value
        end
    end
    return nil
end

-- When the rain comes or goes, for the next two days or just for today.
function PlaceableOfficeWeather.getOutlook(environment, spells, isToday)
    local now = (environment.dayTime or 0) / PlaceableOfficeWeather.HOUR_MS
    local function clock(hour)
        local rounded = math.floor(hour + 0.5)
        return string.format("%02d:00%s", rounded % 24, rounded >= 48 and " in 2 days" or rounded >= 24 and " tomorrow" or "")
    end
    local wetUntil, wetName = nil, nil
    for _, spell in ipairs(spells) do
        if spell.to > now then
            if wetUntil ~= nil then
                if not isWet(spell.name) or spell.from > wetUntil + 0.1 then
                    break
                end
                wetUntil = spell.to
            elseif isWet(spell.name) then
                if spell.from > now then
                    if spell.from > now + 48 or (isToday and spell.from >= 23.5) then
                        break
                    end
                    return string.format("%s from %s", PlaceableOfficeWeather.TEXTS[spell.name], clock(spell.from))
                end
                wetUntil, wetName = spell.to, spell.name
            end
        end
    end
    if wetUntil ~= nil and isToday and wetUntil >= 23.5 then
        return PlaceableOfficeWeather.TEXTS[wetName] .. " for the rest of today"
    elseif wetUntil ~= nil then
        return string.format("%s until %s", PlaceableOfficeWeather.TEXTS[wetName], clock(wetUntil))
    end
    if #spells == 0 then
        return ""
    end
    return isToday and "Dry for the rest of today" or "Dry for the next 2 days"
end

-- Everything the screens show, or nil while the weather isn't ready.
function PlaceableOfficeWeather.getForecast(count, isToday)
    local environment = g_currentMission ~= nil and g_currentMission.environment or nil
    if environment == nil or environment.weather == nil or environment.currentMonotonicDay == nil then
        return nil
    end
    local weather, spells = environment.weather, PlaceableOfficeWeather.getSpells(environment)
    if #spells == 0 then
        return nil
    end
    local result = { days = {}, outlook = PlaceableOfficeWeather.getOutlook(environment, spells, isToday), parts = {},
        date = PlaceableOfficeWeather.getDate(environment, 0, PlaceableOfficeWeather.LONG_MONTHS) }
    for day = 0, count - 1 do
        local entry = { label = day == 0 and "Today" or PlaceableOfficeWeather.getDate(environment, day, PlaceableOfficeWeather.MONTHS), name = PlaceableOfficeWeather.getDayName(spells, day) }
        local forecast = weather.forecast
        if forecast ~= nil and forecast.getDailyForecast ~= nil then
            local ok, daily = pcall(forecast.getDailyForecast, forecast, day)
            if ok and type(daily) == "table" then
                entry.forecastHigh, entry.forecastLow = daily.highTemperature, daily.lowTemperature
                entry.high, entry.low = formatTemperature(daily.highTemperature), formatTemperature(daily.lowTemperature)
            end
        end
        table.insert(result.days, entry)
    end
    -- the forecast can leave out part of today, so take in today's own
    -- temperatures hour by hour as well
    local today = result.days[1]
    local high, low = nil, nil
    for hour = 0, 23 do
        local value = PlaceableOfficeWeather.getTemperature(environment, hour)
        if value ~= nil then
            high, low = math.max(high or value, value), math.min(low or value, value)
        end
    end
    if high ~= nil then
        if today.high ~= nil then
            high = math.max(high, today.forecastHigh)
        end
        if today.low ~= nil then
            low = math.min(low, today.forecastLow)
        end
        today.high, today.low = formatTemperature(high), formatTemperature(low)
    end
    if isToday then
        for _, part in ipairs(PlaceableOfficeWeather.PARTS) do
            table.insert(result.parts, { label = part[1], name = PlaceableOfficeWeather.getName(spells, part[2], part[3]),
                temperature = formatTemperature(PlaceableOfficeWeather.getTemperature(environment, (part[2] + part[3]) / 2)) })
        end
    end
    local now = (environment.dayTime or 0) / PlaceableOfficeWeather.HOUR_MS
    for _, spell in ipairs(spells) do
        if spell.from <= now and now < spell.to then
            result.now = spell.name
        end
    end
    result.now = result.now or result.days[1].name
    result.temperature = formatTemperature(PlaceableOfficeWeather.getTemperature(environment, now))
    return result
end

-- Drawing ------------------------------------------------------------------------

function PlaceableOfficeWeather:updateOfficeWeather()
    local screen = self.officeWeather
    if screen == nil then
        return
    end
    local isBoard = screen.layout == "board"
    local forecast = PlaceableOfficeWeather.getForecast(isBoard and 1 or 4, isBoard)
    if forecast == nil then
        return
    end
    local parts = { forecast.now or "", forecast.temperature or "", forecast.outlook }
    for _, day in ipairs(forecast.days) do
        table.insert(parts, table.concat({ day.label, day.name or "", day.high or "", day.low or "" }, ","))
    end
    -- The game drops the weather that has been, so keep what was forecast for
    -- the parts of today that are over.
    if screen.date ~= g_currentMission.environment.currentMonotonicDay then
        screen.date, screen.partNames = g_currentMission.environment.currentMonotonicDay, {}
    end
    for i, part in ipairs(forecast.parts) do
        part.name = part.name or screen.partNames[i]
        screen.partNames[i] = part.name
        table.insert(parts, table.concat({ part.label, part.name or "", part.temperature or "" }, ","))
    end
    table.insert(parts, forecast.date)
    local signature = table.concat(parts, "|")
    if signature == screen.signature then
        return
    end
    screen.signature = signature
    for _, node in ipairs(screen.nodes) do
        delete(node)
    end
    screen.nodes = {}

    local shapes = getChildAt(screen.overlay, 0)
    local letters = PlaceableOfficeWeather.LETTERS
    if PlaceableOfficeWeather.index == nil then
        PlaceableOfficeWeather.index = {}
        for i, letter in ipairs(letters) do
            PlaceableOfficeWeather.index[letter[1]] = i
        end
    end
    local yellow = getMaterial(getChildAt(shapes, PlaceableOfficeWeather.SHAPES.sun), 0)
    local function add(index, x, y, z, size)
        local node = clone(getChildAt(shapes, index), false, false, false)
        link(screen.root, node)
        setTranslation(node, x, y, z)
        setScale(node, size, size, 1)
        table.insert(screen.nodes, node)
        return node
    end
    local function picture(name, x, y, size)
        for i, part in ipairs(PlaceableOfficeWeather.PICTURES[name] or {}) do
            add(PlaceableOfficeWeather.SHAPES[part[1]], x + part[2] * size, y + part[3] * size, i * 0.0015, part[4] * size)
        end
    end
    -- align: 0 from the left, 0.5 centred, 1 to the right; y is the middle of the capitals
    local function write(text, x, y, size, room, align, material)
        local line, width = {}, 0
        for letter in string.gmatch(text or "", "[%z\1-\127\194-\244][\128-\191]*") do
            local i = PlaceableOfficeWeather.index[letter]
            if i ~= nil then
                table.insert(line, { i, width })
            end
            width = width + (i ~= nil and letters[i][2] or PlaceableOfficeWeather.SPACE)
        end
        if #line == 0 then
            return
        end
        size = math.min(size, room / width)
        for _, item in ipairs(line) do
            local node = add(PlaceableOfficeWeather.FIRST_LETTER + item[1] - 1, x + (item[2] - width * align) * size, y - size / 2, 0.0012, size)
            if material ~= nil then
                setMaterial(node, material, 0)
            end
        end
    end
    local function range(day)
        if day.high == nil or day.low == nil then
            return ""
        end
        return day.high .. " / " .. day.low
    end

    local w, h = screen.width, screen.height
    if isBoard then
        write("FARM WEATHER", -w * 0.465, h * 0.425, h * 0.036, w * 0.45, 0, yellow)
        write(forecast.outlook, w * 0.465, h * 0.425, h * 0.032, w * 0.46, 1)
        picture(forecast.now, -w * 0.345, h * 0.160, h * 0.29)
        write(forecast.temperature, -w * 0.19, h * 0.235, h * 0.135, w * 0.26, 0)
        write(PlaceableOfficeWeather.TEXTS[forecast.now], -w * 0.19, h * 0.095, h * 0.050, w * 0.30, 0)
        local today = forecast.days[1]
        write(forecast.date, w * 0.17, h * 0.265, h * 0.048, w * 0.29, 0, yellow)
        write(today.high ~= nil and "High " .. today.high or nil, w * 0.17, h * 0.165, h * 0.048, w * 0.26, 0)
        write(today.low ~= nil and "Low " .. today.low or nil, w * 0.17, h * 0.075, h * 0.048, w * 0.26, 0)
        for i, part in ipairs(forecast.parts) do
            local x = w * (i - 2) * 0.31
            write(part.label, x, -h * 0.098, h * 0.040, w * 0.26, 0.5, yellow)
            if part.name ~= nil then
                picture(part.name, x - w * 0.065, -h * 0.255, h * 0.19)
                write(part.temperature, x + w * 0.065, -h * 0.250, h * 0.062, w * 0.12, 0.5)
                write(PlaceableOfficeWeather.TEXTS[part.name], x, -h * 0.395, h * 0.036, w * 0.26, 0.5)
            else
                write(part.temperature, x, -h * 0.250, h * 0.062, w * 0.20, 0.5)
                write("Earlier today", x, -h * 0.395, h * 0.036, w * 0.26, 0.5)
            end
        end
    else
        write("FARM WEATHER", -w * 0.47, h * 0.36, h * 0.115, w * 0.5, 0, yellow)
        write(forecast.outlook, w * 0.47, h * 0.36, h * 0.090, w * 0.42, 1)
        for i, day in ipairs(forecast.days) do
            local x = w * (-0.5 + (i - 0.5) * 0.25)
            picture(day.name, x - w * 0.075, -h * 0.13, h * 0.46)
            write(day.label, x - w * 0.025, h * 0.07, h * 0.090, w * 0.14, 0, yellow)
            write(PlaceableOfficeWeather.TEXTS[day.name], x - w * 0.025, -h * 0.13, h * 0.090, w * 0.14, 0)
            write(range(day), x - w * 0.025, -h * 0.33, h * 0.100, w * 0.14, 0)
        end
    end
end
