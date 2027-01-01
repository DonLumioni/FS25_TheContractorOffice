-- This mod was called FS25_TheContractorOffice until 0.1.22.0. A savegame keeps the
-- mod's name with every placed item, so without this the game would leave out all
-- the furniture and buildings placed before. Here the old name is read as the new
-- one. The next save writes the new name.
-- It does nothing while the old mod is still switched on.
OfficeRename = {}
OfficeRename.OLD = "FS25_TheContractorOffice"
OfficeRename.NEW = g_currentModName

function OfficeRename.getFilename(filename)
    local prefix = "$moddir$" .. OfficeRename.OLD .. "/"
    if type(filename) == "string" and string.sub(filename, 1, #prefix) == prefix and not g_modIsLoaded[OfficeRename.OLD] then
        return "$moddir$" .. OfficeRename.NEW .. "/" .. string.sub(filename, #prefix + 1)
    end
    return filename
end

-- Where the old mod kept an item's own settings, such as the channel of a television.
function OfficeRename.getOldKey(key)
    local first, last = string.find(key, "." .. OfficeRename.NEW .. ".", 1, true)
    if first == nil then
        return nil
    end
    return string.sub(key, 1, first) .. OfficeRename.OLD .. string.sub(key, last)
end

-- The key to read an item's settings from: its own, or the old one if only that is there.
function OfficeRename.getSavedKey(xmlFile, key)
    local oldKey = OfficeRename.getOldKey(key)
    if oldKey ~= nil and not xmlFile:hasProperty(key) and xmlFile:hasProperty(oldKey) then
        return oldKey
    end
    return key
end

function OfficeRename.registerOldPath(schema, valueType, basePath, attribute, description)
    local oldPath = OfficeRename.getOldKey(basePath)
    if oldPath ~= nil then
        schema:register(valueType, oldPath .. attribute, description)
    end
end

local convertFromNetworkFilename = NetworkUtil.convertFromNetworkFilename
function NetworkUtil.convertFromNetworkFilename(filename, ...)
    return convertFromNetworkFilename(OfficeRename.getFilename(filename), ...)
end
