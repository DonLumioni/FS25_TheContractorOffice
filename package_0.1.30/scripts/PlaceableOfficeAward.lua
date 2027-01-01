-- Writes text on awards and name tags. In each <line>:
--   {title}  "Best New Contracting Firm of <last year>"
--   {left}   and {right}, swirls for the two sides of a line
--   {firm}   the owner's company name from The Contractor (by Ozz), or the
--            farm's name without it
--   {year}   last year, such as "Year 3"; the line is left out in a game's
--            first year
--   {staff1} the name of the farm's first worker in The Contractor, {staff2} the
--            second and so on; left blank when there are fewer
-- A line with its own translation and rotation stands by itself.
-- The letters are shapes in i3d/officeLetters.i3d, in the order of LETTERS.
PlaceableOfficeAward = {}
PlaceableOfficeAward.OVERLAY = "i3d/officeLetters.i3d"
PlaceableOfficeAward.SPACE = 0.38        -- widths are in capital heights
PlaceableOfficeAward.TITLE = "Best New Contracting Firm"
-- Each letter and its width.
PlaceableOfficeAward.LETTERS = {
    { "!", 0.509 }, { "\"", 0.848 }, { "#", 0.764 }, { "$", 0.764 }, { "%", 1.527 }, { "&", 1.272 }, { "'", 0.424 }, { "(", 0.509 },
    { ")", 0.509 }, { "*", 0.764 }, { "+", 0.870 }, { ",", 0.382 }, { "-", 0.509 }, { ".", 0.382 }, { "/", 0.424 }, { "0", 0.764 },
    { "1", 0.764 }, { "2", 0.764 }, { "3", 0.764 }, { "4", 0.764 }, { "5", 0.764 }, { "6", 0.764 }, { "7", 0.764 }, { "8", 0.764 },
    { "9", 0.764 }, { ":", 0.509 }, { ";", 0.509 }, { "<", 0.870 }, { "=", 0.870 }, { ">", 0.870 }, { "?", 0.764 }, { "@", 1.421 },
    { "A", 1.103 }, { "B", 1.019 }, { "C", 1.103 }, { "D", 1.103 }, { "E", 1.019 }, { "F", 0.933 }, { "G", 1.188 }, { "H", 1.188 },
    { "I", 0.594 }, { "J", 0.764 }, { "K", 1.188 }, { "L", 1.019 }, { "M", 1.441 }, { "N", 1.103 }, { "O", 1.188 }, { "P", 0.933 },
    { "Q", 1.188 }, { "R", 1.103 }, { "S", 0.849 }, { "T", 1.019 }, { "U", 1.103 }, { "V", 1.103 }, { "W", 1.527 }, { "X", 1.103 },
    { "Y", 1.103 }, { "Z", 1.019 }, { "[", 0.509 }, { "\\", 0.424 }, { "]", 0.509 }, { "^", 0.887 }, { "_", 0.764 }, { "`", 0.509 },
    { "a", 0.764 }, { "b", 0.849 }, { "c", 0.678 }, { "d", 0.849 }, { "e", 0.678 }, { "f", 0.509 }, { "g", 0.764 }, { "h", 0.849 },
    { "i", 0.424 }, { "j", 0.509 }, { "k", 0.849 }, { "l", 0.424 }, { "m", 1.272 }, { "n", 0.849 }, { "o", 0.764 }, { "p", 0.849 },
    { "q", 0.849 }, { "r", 0.678 }, { "s", 0.594 }, { "t", 0.509 }, { "u", 0.849 }, { "v", 0.764 }, { "w", 1.103 }, { "x", 0.764 },
    { "y", 0.764 }, { "z", 0.678 }, { "{", 0.602 }, { "|", 0.336 }, { "}", 0.602 }, { "~", 0.794 }, { "¡", 0.509 }, { "¢", 0.764 },
    { "£", 0.764 }, { "¤", 0.764 }, { "¥", 0.764 }, { "¦", 0.336 }, { "§", 0.764 }, { "¨", 0.509 }, { "©", 1.141 }, { "ª", 0.458 },
    { "«", 0.764 }, { "¬", 0.870 }, { "®", 1.141 }, { "¯", 0.764 }, { "°", 0.611 }, { "±", 0.838 }, { "²", 0.458 }, { "³", 0.458 },
    { "´", 0.509 }, { "µ", 0.880 }, { "¶", 0.825 }, { "·", 0.509 }, { "¸", 0.509 }, { "¹", 0.458 }, { "º", 0.504 }, { "»", 0.764 },
    { "¼", 1.145 }, { "½", 1.145 }, { "¾", 1.145 }, { "¿", 0.764 }, { "À", 1.103 }, { "Á", 1.103 }, { "Â", 1.103 }, { "Ã", 1.103 },
    { "Ä", 1.103 }, { "Å", 1.103 }, { "Æ", 1.527 }, { "Ç", 1.103 }, { "È", 1.019 }, { "É", 1.019 }, { "Ê", 1.019 }, { "Ë", 1.019 },
    { "Ì", 0.594 }, { "Í", 0.594 }, { "Î", 0.594 }, { "Ï", 0.594 }, { "Ð", 1.103 }, { "Ñ", 1.103 }, { "Ò", 1.188 }, { "Ó", 1.188 },
    { "Ô", 1.188 }, { "Õ", 1.188 }, { "Ö", 1.188 }, { "×", 0.870 }, { "Ø", 1.188 }, { "Ù", 1.103 }, { "Ú", 1.103 }, { "Û", 1.103 },
    { "Ü", 1.103 }, { "Ý", 1.103 }, { "Þ", 0.933 }, { "ß", 0.849 }, { "à", 0.764 }, { "á", 0.764 }, { "â", 0.764 }, { "ã", 0.764 },
    { "ä", 0.764 }, { "å", 0.764 }, { "æ", 1.103 }, { "ç", 0.678 }, { "è", 0.678 }, { "é", 0.678 }, { "ê", 0.678 }, { "ë", 0.678 },
    { "ì", 0.424 }, { "í", 0.424 }, { "î", 0.424 }, { "ï", 0.424 }, { "ð", 0.764 }, { "ñ", 0.849 }, { "ò", 0.764 }, { "ó", 0.764 },
    { "ô", 0.764 }, { "õ", 0.764 }, { "ö", 0.764 }, { "÷", 0.838 }, { "ø", 0.764 }, { "ù", 0.849 }, { "ú", 0.849 }, { "û", 0.849 },
    { "ü", 0.849 }, { "ý", 0.764 }, { "þ", 0.849 }, { "ÿ", 0.764 }, { "Ā", 1.103 }, { "ā", 0.764 }, { "Ă", 1.103 }, { "ă", 0.764 },
    { "Ą", 1.103 }, { "ą", 0.764 }, { "Ć", 1.103 }, { "ć", 0.678 }, { "Ĉ", 1.103 }, { "ĉ", 0.678 }, { "Ċ", 1.103 }, { "ċ", 0.678 },
    { "Č", 1.103 }, { "č", 0.678 }, { "Ď", 1.103 }, { "ď", 1.120 }, { "Đ", 1.103 }, { "đ", 0.849 }, { "Ē", 1.019 }, { "ē", 0.678 },
    { "Ĕ", 1.019 }, { "ĕ", 0.678 }, { "Ė", 1.019 }, { "ė", 0.678 }, { "Ę", 1.019 }, { "ę", 0.678 }, { "Ě", 1.019 }, { "ě", 0.678 },
    { "Ĝ", 1.188 }, { "ĝ", 0.764 }, { "Ğ", 1.188 }, { "ğ", 0.764 }, { "Ġ", 1.188 }, { "ġ", 0.764 }, { "Ģ", 1.188 }, { "ģ", 0.764 },
    { "Ĥ", 1.188 }, { "ĥ", 0.849 }, { "Ħ", 1.188 }, { "ħ", 0.849 }, { "Ĩ", 0.594 }, { "ĩ", 0.424 }, { "Ī", 0.594 }, { "ī", 0.424 },
    { "Ĭ", 0.594 }, { "ĭ", 0.424 }, { "Į", 0.594 }, { "į", 0.424 }, { "İ", 0.594 }, { "ı", 0.424 }, { "Ĳ", 1.257 }, { "ĳ", 0.843 },
    { "Ĵ", 0.764 }, { "ĵ", 0.509 }, { "Ķ", 1.188 }, { "ķ", 0.849 }, { "ĸ", 0.849 }, { "Ĺ", 1.019 }, { "ĺ", 0.424 }, { "Ļ", 1.019 },
    { "ļ", 0.424 }, { "Ľ", 1.019 }, { "ľ", 0.716 }, { "Ŀ", 1.019 }, { "ŀ", 0.604 }, { "Ł", 1.019 }, { "ł", 0.424 }, { "Ń", 1.103 },
    { "ń", 0.849 }, { "Ņ", 1.103 }, { "ņ", 0.849 }, { "Ň", 1.103 }, { "ň", 0.849 }, { "ŉ", 1.113 }, { "Ŋ", 1.174 }, { "ŋ", 0.849 },
    { "Ō", 1.188 }, { "ō", 0.764 }, { "Ŏ", 1.188 }, { "ŏ", 0.764 }, { "Ő", 1.188 }, { "ő", 0.764 }, { "Œ", 1.527 }, { "œ", 1.103 },
    { "Ŕ", 1.103 }, { "ŕ", 0.678 }, { "Ŗ", 1.103 }, { "ŗ", 0.678 }, { "Ř", 1.103 }, { "ř", 0.678 }, { "Ś", 0.849 }, { "ś", 0.594 },
    { "Ŝ", 0.849 }, { "ŝ", 0.594 }, { "Ş", 0.849 }, { "ş", 0.594 }, { "Š", 0.849 }, { "š", 0.594 }, { "Ţ", 1.019 }, { "ţ", 0.509 },
    { "Ť", 1.019 }, { "ť", 0.796 }, { "Ŧ", 1.019 }, { "ŧ", 0.509 }, { "Ũ", 1.103 }, { "ũ", 0.849 }, { "Ū", 1.103 }, { "ū", 0.849 },
    { "Ŭ", 1.103 }, { "ŭ", 0.849 }, { "Ů", 1.103 }, { "ů", 0.849 }, { "Ű", 1.103 }, { "ű", 0.849 }, { "Ų", 1.103 }, { "ų", 0.849 },
    { "Ŵ", 1.527 }, { "ŵ", 1.103 }, { "Ŷ", 1.103 }, { "ŷ", 0.764 }, { "Ÿ", 1.103 }, { "Ź", 1.019 }, { "ź", 0.678 }, { "Ż", 1.019 },
    { "ż", 0.678 }, { "Ž", 1.019 }, { "ž", 0.678 }, { "ſ", 0.424 }, { "Ά", 1.103 }, { "·", 0.509 }, { "Έ", 1.220 }, { "Ή", 1.389 },
    { "Ί", 0.797 }, { "Ό", 1.188 }, { "Ύ", 1.321 }, { "Ώ", 1.223 }, { "ΐ", 0.474 }, { "Α", 1.103 }, { "Β", 1.019 }, { "Γ", 0.972 },
    { "Δ", 0.957 }, { "Ε", 1.019 }, { "Ζ", 1.019 }, { "Η", 1.188 }, { "Θ", 1.188 }, { "Ι", 0.594 }, { "Κ", 1.188 }, { "Λ", 1.095 },
    { "Μ", 1.441 }, { "Ν", 1.103 }, { "Ξ", 1.034 }, { "Ο", 1.188 }, { "Π", 1.188 }, { "Ρ", 0.933 }, { "Σ", 0.999 }, { "Τ", 1.019 },
    { "Υ", 1.103 }, { "Φ", 1.266 }, { "Χ", 1.103 }, { "Ψ", 1.191 }, { "Ω", 1.223 }, { "Ϊ", 0.594 }, { "Ϋ", 1.103 }, { "ά", 0.852 },
    { "έ", 0.652 }, { "ή", 0.867 }, { "ί", 0.474 }, { "ΰ", 0.793 }, { "α", 0.852 }, { "β", 0.805 }, { "γ", 0.714 }, { "δ", 0.793 },
    { "ε", 0.652 }, { "ζ", 0.631 }, { "η", 0.867 }, { "θ", 0.797 }, { "ι", 0.474 }, { "κ", 0.848 }, { "λ", 0.750 }, { "μ", 0.866 },
    { "ν", 0.682 }, { "ξ", 0.681 }, { "ο", 0.764 }, { "π", 0.837 }, { "ρ", 0.817 }, { "ς", 0.644 }, { "σ", 0.831 }, { "τ", 0.704 },
    { "υ", 0.793 }, { "φ", 0.953 }, { "χ", 0.705 }, { "ψ", 1.051 }, { "ω", 1.116 }, { "ϊ", 0.474 }, { "ϋ", 0.793 }, { "ό", 0.764 },
    { "ύ", 0.793 }, { "ώ", 1.116 }, { "Ё", 1.019 }, { "Ђ", 1.221 }, { "Ѓ", 0.972 }, { "Є", 1.036 }, { "Ѕ", 0.849 }, { "І", 0.594 },
    { "Ї", 0.594 }, { "Ј", 0.764 }, { "Љ", 1.532 }, { "Њ", 1.530 }, { "Ћ", 1.221 }, { "Ќ", 1.107 }, { "Ѝ", 1.188 }, { "Ў", 1.121 },
    { "Џ", 1.188 }, { "А", 1.103 }, { "Б", 1.010 }, { "В", 1.019 }, { "Г", 0.972 }, { "Д", 1.051 }, { "Е", 1.019 }, { "Ж", 1.510 },
    { "З", 0.806 }, { "И", 1.188 }, { "Й", 1.188 }, { "К", 1.107 }, { "Л", 1.138 }, { "М", 1.441 }, { "Н", 1.188 }, { "О", 1.188 },
    { "П", 1.188 }, { "Р", 0.933 }, { "С", 1.103 }, { "Т", 1.019 }, { "У", 1.121 }, { "Ф", 1.312 }, { "Х", 1.103 }, { "Ц", 1.188 },
    { "Ч", 1.121 }, { "Ш", 1.677 }, { "Щ", 1.677 }, { "Ъ", 1.169 }, { "Ы", 1.500 }, { "Ь", 1.010 }, { "Э", 1.036 }, { "Ю", 1.720 },
    { "Я", 1.103 }, { "а", 0.764 }, { "б", 0.764 }, { "в", 0.825 }, { "г", 0.694 }, { "д", 0.773 }, { "е", 0.678 }, { "ж", 1.107 },
    { "з", 0.614 }, { "и", 0.880 }, { "й", 0.880 }, { "к", 0.880 }, { "л", 0.857 }, { "м", 1.040 }, { "н", 0.880 }, { "о", 0.764 },
    { "п", 0.880 }, { "р", 0.849 }, { "с", 0.678 }, { "т", 0.750 }, { "у", 0.764 }, { "ф", 1.057 }, { "х", 0.764 }, { "ц", 0.880 },
    { "ч", 0.861 }, { "ш", 1.289 }, { "щ", 1.289 }, { "ъ", 0.890 }, { "ы", 1.192 }, { "ь", 0.808 }, { "э", 0.660 }, { "ю", 1.167 },
    { "я", 0.826 }, { "ѐ", 0.678 }, { "ё", 0.678 }, { "ђ", 0.820 }, { "ѓ", 0.694 }, { "є", 0.660 }, { "ѕ", 0.594 }, { "і", 0.424 },
    { "ї", 0.424 }, { "ј", 0.509 }, { "љ", 1.191 }, { "њ", 1.217 }, { "ћ", 0.849 }, { "ќ", 0.880 }, { "ѝ", 0.880 }, { "ў", 0.764 },
    { "џ", 0.880 }, { "Ґ", 0.794 }, { "ґ", 0.594 }, { "Ș", 0.849 }, { "ș", 0.594 }, { "Ț", 1.019 }, { "ț", 0.509 }, { "ẞ", 1.157 },
    { "–", 0.764 }, { "—", 1.527 }, { "‘", 0.509 }, { "’", 0.509 }, { "“", 0.764 }, { "”", 0.764 }, { "„", 0.764 }, { "•", 0.535 },
    { "…", 1.527 }, { "€", 0.764 }, { "™", 1.527 },
    -- the swirls, under two characters no name has
    { "\238\128\128", 4.19 }, { "\238\128\129", 4.19 },
}

function PlaceableOfficeAward.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeAward.registerXMLPaths(schema, basePath)
    local key = basePath .. ".officeAward"
    schema:register(XMLValueType.NODE_INDEX, key .. "#root", "Node the letters are placed under")
    schema:register(XMLValueType.STRING, key .. "#translation", "Middle of the plaque, x y z in metres")
    schema:register(XMLValueType.STRING, key .. "#rotation", "x y z in degrees")
    schema:register(XMLValueType.STRING, key .. ".line(?)#text", "Text, with {title}, {firm}, {year} or {staff1}")
    schema:register(XMLValueType.STRING, key .. ".line(?)#translation", "Middle of this line, if not on the plaque")
    schema:register(XMLValueType.STRING, key .. ".line(?)#rotation", "x y z in degrees, with a translation")
    schema:register(XMLValueType.FLOAT, key .. ".line(?)#height", "Height above the middle of the plaque")
    schema:register(XMLValueType.FLOAT, key .. ".line(?)#size", "Largest letter size")
    schema:register(XMLValueType.FLOAT, key .. ".line(?)#width", "Room for the line")
    schema:register(XMLValueType.NODE_INDEX, key .. ".line(?)#materialNode", "Shape whose material the letters take")
end

function PlaceableOfficeAward.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeAward", PlaceableOfficeAward.updateOfficeAward)
end

function PlaceableOfficeAward.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeAward)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeAward)
    SpecializationUtil.registerEventListener(placeableType, "onOwnerChanged", PlaceableOfficeAward)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeAward)
end

local function numbers(text)
    local values = {}
    for value in string.gmatch(text or "", "%S+") do
        table.insert(values, tonumber(value))
    end
    return values[1] or 0, values[2] or 0, values[3] or 0
end

function PlaceableOfficeAward:onLoad(savegame)
    if not self.isClient then
        return
    end
    local parent = self.xmlFile:getValue("placeable.officeAward#root", nil, self.components, self.i3dMappings)
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(PlaceableOfficeAward.OVERLAY, self.baseDirectory), false, false)
    if parent == nil or overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the plaque letters")
        return
    end
    self.officeAwardRequestId = requestId
    -- turned about the upright axis by its own node, then tilted
    local function plaque(translation, rotation)
        local turn, root = createTransformGroup("plaqueTurn"), createTransformGroup("plaqueText")
        link(parent, turn)
        link(turn, root)
        local rx, ry, rz = numbers(rotation)
        setTranslation(turn, numbers(translation))
        setRotation(turn, 0, math.rad(ry), 0)
        setRotation(root, math.rad(rx), 0, math.rad(rz))
        return root
    end
    local root = plaque(self.xmlFile:getValue("placeable.officeAward#translation"), self.xmlFile:getValue("placeable.officeAward#rotation"))
    local award = { overlay = overlay, letters = {}, lines = {} }
    self.xmlFile:iterate("placeable.officeAward.line", function(_, key)
        local node = self.xmlFile:getValue(key .. "#materialNode", nil, self.components, self.i3dMappings)
        local translation = self.xmlFile:getValue(key .. "#translation")
        table.insert(award.lines, { root = translation ~= nil and plaque(translation, self.xmlFile:getValue(key .. "#rotation")) or root,
            text = self.xmlFile:getValue(key .. "#text") or "",
            height = self.xmlFile:getValue(key .. "#height") or 0,
            size = self.xmlFile:getValue(key .. "#size") or 0.02,
            width = self.xmlFile:getValue(key .. "#width") or 0.6,
            material = node ~= nil and getMaterial(node, 0) or nil })
    end)
    self.officeAward = award
    self:updateOfficeAward()
end

function PlaceableOfficeAward:onFinalizePlacement()
    if self.officeAward == nil then
        return
    end
    -- the hourly check picks up a new year and a renamed company
    g_messageCenter:subscribe(MessageType.HOUR_CHANGED, self.updateOfficeAward, self)
    g_messageCenter:subscribe(MessageType.PLAYER_FARM_CHANGED, self.updateOfficeAward, self)
    g_messageCenter:subscribe(MessageType.PLAYER_CREATED, self.updateOfficeAward, self)
    -- The Contractor sends this when its data changes, such as after a hire
    if MessageType.TC_DATA_UPDATED ~= nil then
        g_messageCenter:subscribe(MessageType.TC_DATA_UPDATED, self.updateOfficeAward, self)
    end
    self:updateOfficeAward()
end

function PlaceableOfficeAward:onOwnerChanged()
    self:updateOfficeAward()
end

function PlaceableOfficeAward:onDelete()
    g_messageCenter:unsubscribeAll(self)
    if self.officeAward ~= nil then
        delete(self.officeAward.overlay)
        self.officeAward = nil
    end
    if self.officeAwardRequestId ~= nil then
        g_i3DManager:releaseSharedI3DFile(self.officeAwardRequestId)
        self.officeAwardRequestId = nil
    end
end

-- The company's name, else the farm's, else nothing.
function PlaceableOfficeAward.getFirmName(farmId)
    if farmId == nil or farmId == 0 then
        return ""
    end
    local contractor = g_currentMission.TheContractor
    local company = contractor ~= nil and contractor.Company or nil
    if company ~= nil and company.getCompanyName ~= nil then
        local ok, name = pcall(company.getCompanyName, company, farmId)
        if ok and type(name) == "string" and name ~= "" then
            return name
        end
    end
    local farm = g_farmManager ~= nil and g_farmManager:getFarmById(farmId) or nil
    return farm ~= nil and farm.name or ""
end

-- The names of the farm's own workers in The Contractor, without agency
-- temps, always in the same order.
function PlaceableOfficeAward.getStaffNames(farmId)
    local names = {}
    local contractor = g_currentMission.TheContractor
    local staff = contractor ~= nil and contractor.Staff or nil
    if farmId == nil or farmId == 0 or staff == nil or staff.getPermanentRoster == nil then
        return names
    end
    local ok, roster = pcall(staff.getPermanentRoster, staff, farmId)
    if ok and type(roster) == "table" then
        table.sort(roster, function(a, b)
            return (a.id or 0) < (b.id or 0)
        end)
        for _, worker in ipairs(roster) do
            table.insert(names, tostring(worker.name or ""))
        end
    end
    return names
end

-- Last year as the plaques show it, or nil in a game's first year.
function PlaceableOfficeAward.getYear()
    local environment = g_currentMission.environment
    local year = environment ~= nil and environment.currentYear or 1
    -- The Contractor's calendar, so the year is the one its menu shows
    local calendar = FS25_TheContractor ~= nil and FS25_TheContractor.TCCalendar or nil
    if calendar ~= nil and calendar.getDisplayYear ~= nil then
        local ok, shown = pcall(calendar.getDisplayYear, year, environment.currentPeriod)
        if ok and type(shown) == "number" then
            year = shown
        end
    end
    year = year - 1
    if year < 1 then
        return nil
    end
    return string.format(year >= 1000 and "%d" or "Year %d", year)
end

-- A line's text with the names filled in, or "" if it needs a year and
-- there isn't one yet.
function PlaceableOfficeAward.fillIn(text, firm, year, staff)
    if year == nil and string.find(text, "{year}", 1, true) ~= nil then
        return ""
    end
    local title = PlaceableOfficeAward.TITLE .. (year ~= nil and " of " .. year or "")
    local values = { title = title, firm = firm, year = year, left = "\238\128\128", right = "\238\128\129" }
    text = string.gsub(text, "{staff(%d+)}", function(number)
        return staff[tonumber(number)] or ""
    end)
    return (string.gsub(text, "{(%a+)}", values))
end

function PlaceableOfficeAward.getLetterIndex()
    if PlaceableOfficeAward.index == nil then
        PlaceableOfficeAward.index = {}
        for i, letter in ipairs(PlaceableOfficeAward.LETTERS) do
            PlaceableOfficeAward.index[letter[1]] = i
        end
    end
    return PlaceableOfficeAward.index
end

function PlaceableOfficeAward:updateOfficeAward()
    local award = self.officeAward
    if award == nil then
        return
    end
    local farmId = self:getOwnerFarmId()
    if self.propertyState == PlaceablePropertyState.CONSTRUCTION_PREVIEW or farmId == nil or farmId == 0 then
        farmId = g_currentMission:getFarmId()
    end
    local firm, year = PlaceableOfficeAward.getFirmName(farmId), PlaceableOfficeAward.getYear()
    local staff = PlaceableOfficeAward.getStaffNames(farmId)
    local signature = firm .. "\n" .. (year or "") .. "\n" .. table.concat(staff, "\n")
    if signature == award.signature then
        return
    end
    award.signature = signature
    for _, node in ipairs(award.letters) do
        delete(node)
    end
    award.letters = {}
    local shapes = getChildAt(award.overlay, 0)
    local index = PlaceableOfficeAward.getLetterIndex()
    local function write(root, text, height, size, room, material)
        local line, width = {}, 0
        for letter in string.gmatch(text, "[%z\1-\127\194-\244][\128-\191]*") do
            local i = index[letter]
            if i ~= nil then
                table.insert(line, { i - 1, width })
                width = width + PlaceableOfficeAward.LETTERS[i][2]
            else
                width = width + PlaceableOfficeAward.SPACE
            end
        end
        if #line == 0 then
            return
        end
        size = math.min(size, room / width)
        for _, item in ipairs(line) do
            local node = clone(getChildAt(shapes, item[1]), false, false, false)
            link(root, node)
            setTranslation(node, (item[2] - width / 2) * size, height - size / 2, 0)
            setScale(node, size, size, 1)
            if material ~= nil then
                setMaterial(node, material, 0)
            end
            table.insert(award.letters, node)
        end
    end
    for _, line in ipairs(award.lines) do
        write(line.root, PlaceableOfficeAward.fillIn(line.text, firm, year, staff), line.height, line.size, line.width, line.material)
    end
end
