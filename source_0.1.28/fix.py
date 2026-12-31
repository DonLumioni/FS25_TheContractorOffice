import re
def sub(p,a,b):
    s=open(p,newline='').read(); crlf='\r\n' in s; s=s.replace('\r\n','\n'); assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    open(p,'w',newline='').write(s.replace('\n','\r\n') if crlf else s)
def helper(cls,choice): return f'''
-- FS25_unlimitedColorConfigurations makes the game add its own paint colours to every colour
-- choice. We have no pictures for those, so our choices stay the ones in the building's XML.
local {choice} = {{}}
Class({choice}, PlaceableConfigurationItemColor)

function {choice}.postLoad(xmlFile, baseKey, baseDir, customEnvironment, isMod, configurationItems, storeItem, configName)
    PlaceableConfigurationItem.postLoad(xmlFile, baseKey, baseDir, customEnvironment, isMod, configurationItems, storeItem, configName)
    for _, item in ipairs(configurationItems) do
        if item.isDefault then
            return
        end
    end
    if #configurationItems > 0 then
        configurationItems[1].isDefault = true
        configurationItems[1].price = 0
    end
end

-- The number of the chosen picture: always one of the choices in the XML, whatever a save or
-- another mod asks for.
function {cls}.getChoice(xmlFile, kind, chosen)
    local key = string.format("placeable.%sConfigurations.%sConfiguration", kind, kind)
    local default = 1
    local count = 0
    while xmlFile:hasProperty(string.format("%s(%d)", key, count)) do
        if xmlFile:getValue(string.format("%s(%d)#isDefault", key, count), false) then
            default = count + 1
        end
        count = count + 1
    end
    if chosen ~= nil and chosen >= 1 and chosen <= count then
        return chosen
    end
    return default
end
'''
Y='/tmp/yy/scripts/PlaceableYardColour.lua'; O='/tmp/f281/scripts/PlaceableOfficeColour.lua'
for p,c,ch in ((Y,'PlaceableYardColour','YardColourChoice'),(O,'PlaceableOfficeColour','OfficeColourChoice')):
    sub(p,f'\nfunction {c}.prerequisitesPresent',helper(c,ch)+f'\nfunction {c}.prerequisitesPresent')
    sub(p,'nil, PlaceableConfigurationItemColor)\n',f'nil, {ch})\n')
    sub(p,'local index = self.configurations ~= nil and self.configurations[kind] or 1',f'local index = {c}.getChoice(self.xmlFile, kind, self.configurations ~= nil and self.configurations[kind] or nil)')
T='/tmp/f281/scripts/OfficeWorkshopTab.lua'
sub(T,'''    local icon = hasIcon and frame.MOD_DIR .. "images/icons/workshop/workshop_manage.dds" or directory .. "gui/workshopTab.dds"
''','''    -- Newer versions of Advanced Damage System no longer have this picture: use our own then.
    local icon = hasIcon and frame.MOD_DIR .. "images/icons/workshop/workshop_manage.dds" or nil
    if icon == nil or not fileExists(icon) then
        icon = directory .. "gui/workshopTab.dds"
    end
''')
sub('/tmp/yy/modDesc.xml','<version>0.3.16.0<','<version>0.3.16.1<')
sub('/tmp/f281/modDesc.xml','<version>0.1.28.1<','<version>0.1.28.2<')
