local mod = RegisterMod("Clear Chinese", 1)
local prefs = {eid=true, pickup=true, character=true, scale=1}
if ImGui and mod.HasData then
    local json = require("json")
    if mod:HasData() then
        local ok, saved = pcall(json.decode, mod:LoadData())
        if ok and type(saved)=="table" then
            for key,value in pairs(prefs) do
                if type(value)==type(saved[key]) then prefs[key]=saved[key] end
            end
            prefs.scale=math.min(1.1,math.max(.8,prefs.scale))
        end
    end
    local function change(key)
        return function(value)
            prefs[key]=value
            mod:SaveData(json.encode(prefs))
            if EID and EID.ResetDescCache then EID:ResetDescCache() end
        end
    end
    ImGui.CreateMenu("ClearZHMenu","清晰中文")
    ImGui.AddCheckbox("ClearZHMenu","ClearZHEID","高清 EID 图鉴",change("eid"),prefs.eid)
    ImGui.AddCheckbox("ClearZHMenu","ClearZHPickup","高清拾取提示",change("pickup"),prefs.pickup)
    ImGui.AddCheckbox("ClearZHMenu","ClearZHCharacter","模组角色说明",change("character"),prefs.character)
    ImGui.AddSliderFloat("ClearZHMenu","ClearZHScale","图鉴字号",change("scale"),prefs.scale,.8,1.1,"%.2f")
end
local chars = include and include("clearzh_chars")
local function supported(text)
    if text:find("%c") or text:sub(1,1) == "#" then return false end
    if not chars then return true end
    for c in text:gmatch("[\128-\255][\128-\191]*") do
        if not chars:find(c, 1, true) then return false end
    end
    return true
end
local function loadFont(name)
    local font = Font()
    -- REPENTOGON resolves mods/ from the Steam installation, including at startup.
    font:Load("mods/clear_zh/resources/font/" .. name .. ".fnt", "")
    if font:IsLoaded() then
        font:SetMissingCharacter(2)
        return font
    end
end

local body
local installed
mod:AddCallback(ModCallbacks.MC_POST_GAME_STARTED, function()
    if not EID or not EID.printDescription or installed == EID then return end
    body = body or loadFont("clearzh")
    local font = body
    if not font then
        Isaac.DebugString("Clear Chinese: EID font unavailable, keeping original")
        return
    end
    local hd = {}
    function hd:GetStringWidthUTF8(text)
        if not supported(text) then return self.fallback:GetStringWidthUTF8(text) end
        return font:GetStringWidthUTF8(text) * prefs.scale / 2
    end
    function hd:DrawStringScaledUTF8(text, x, y, sx, sy, ...)
        if not supported(text) then return self.fallback:DrawStringScaledUTF8(text,x,y,sx,sy,...) end
        font:DrawStringScaledUTF8(text, x, y, sx * prefs.scale / 2, sy * prefs.scale / 2, ...)
    end

    local draw = EID.printDescription
    function EID:printDescription(...)
        local config = self.Config
        local kind = config.FontType
        if not prefs.eid or self.font==hd or (kind ~= "cn_alt" and kind ~= "cn_default" and kind ~= "cn_old") then
            return draw(self, ...)
        end
        -- Keep EID's own font and saved settings outside this draw call.
        local old, line, width, current = self.font, config.LineHeight, config.TextboxWidth, self.lineHeight
        hd.fallback = old
        self.font = hd
        config.LineHeight = math.max(line, math.ceil(21*prefs.scale))
        config.TextboxWidth = math.max(tonumber(width), 196*prefs.scale)
        local ok, result = pcall(draw, self, ...)
        self.font, config.LineHeight, config.TextboxWidth, self.lineHeight = old, line, width, current
        if not ok then error(result, 0) end
        return result
    end
    installed = EID
    Isaac.DebugString("Clear Chinese: 2x EID atlas ready")
end)

if not ModCallbacks.MC_PRE_ITEM_TEXT_DISPLAY then return end

local titleFont, streak, active

mod:AddCallback(ModCallbacks.MC_PRE_ITEM_TEXT_DISPLAY, function(_, title, sub, sticky, curse)
    if not prefs.pickup or sticky or curse then return end
    active = nil
    sub = sub or ""
    if not title or title == "" or not (title..sub):find("[\228-\233]") then return end
    if not supported(title) or not supported(sub) then return end
    titleFont = titleFont or loadFont("clearzh_title")
    body = body or loadFont("clearzh")
    if not titleFont or not body then return end
    local tw = titleFont:GetStringWidthUTF8(title)/2
    local sw = body:GetStringWidthUTF8(sub)/2
    local fit = math.min(1, math.min(330, Isaac.GetScreenWidth()-40)/math.max(1,tw,sw))
    if tw <= 0 or fit < 0.78 then return end
    if not streak then
        streak = Sprite()
        streak:Load("gfx/ui/ui_streak.anm2", true)
    end
    if not streak:IsLoaded() then return end
    streak:Play("Text", true)
    if not streak:IsPlaying("Text") or not streak:GetNullFrame("Center") then return end
    active = {title=title, sub=sub, tw=tw, sw=sw, fit=fit}
    return false
end)

mod:AddCallback(ModCallbacks.MC_POST_GAME_STARTED, function() active=nil end)
mod:AddCallback(ModCallbacks.MC_POST_UPDATE, function()
    if not active then return end
    streak:Update()
    if streak:IsFinished("Text") then active=nil end
end)

mod:AddCallback(ModCallbacks.MC_POST_HUD_RENDER, function()
    if not active or not Game():GetHUD():IsVisible() then return end
    local anchor = streak:GetNullFrame("Center")
    if not anchor or not anchor:IsVisible() then return end
    local origin = Vector(Isaac.GetScreenWidth()/2, math.floor(Isaac.GetScreenHeight()*.22))
    streak:Render(origin)
    local center = origin + anchor:GetPos()
    local scale = anchor:GetScale()
    local factor = scale.X > 10 and active.fit/100 or active.fit
    local sx, sy = scale.X*factor, scale.Y*factor
    local function draw(font, text, width, offset, color)
        font:DrawStringScaledUTF8(text, center.X-width*sx/2, center.Y+offset*sy, sx/2, sy/2, color, 0, false)
    end
    draw(titleFont,active.title,active.tw,active.sub=="" and -12 or -23,KColor(1,1,1,1))
    if active.sub~="" then draw(body,active.sub,active.sw,1,KColor(.95,.93,.88,1)) end
end)

if not CharacterMenu or not EntityConfig then return end
local selected, caption
local function localized(category, name)
    if not name then return end
    if name:sub(1,1)=="#" then name=Isaac.GetString(category,name:sub(2)) end
    if name and name~="" and supported(name) then return name end
end
local function characterText(id)
    local player=EntityConfig.GetPlayer(id)
    if not player or player:IsHidden() then return end
    local name=localized("Players",player:GetName())
    if not name then return end
    body=body or loadFont("clearzh")
    if not body then return end
    local maxWidth=Isaac.GetScreenWidth()-50
    for _,item in ipairs(player:GetCollectibles()) do
        local cfg=Isaac.GetItemConfig():GetCollectible(item)
        local label=cfg and localized("Items",cfg.Name)
        if label and body:GetStringWidthUTF8(name.."   "..label)*.4<=maxWidth then
            name=name.."   "..label
        end
    end
    return name
end
mod:AddCallback(ModCallbacks.MC_MAIN_MENU_RENDER,function()
    if not prefs.character or MenuManager.GetActiveMenu()~=MainMenuType.CHARACTER
        or CharacterMenu.GetActiveStatus()~=0 or not CharacterMenu.GetIsCharacterUnlocked() then
        selected=nil
        return
    end
    local id=CharacterMenu.GetSelectedCharacterPlayerType()
    if not id or id<41 then selected=nil return end
    if selected~=id then
        selected=id
        local ok,text=pcall(characterText,id)
        caption=ok and text
    end
    if caption then
        local w=body:GetStringWidthUTF8(caption)
        local screen=Isaac.GetScreenWidth()
        local scale=math.min(.4,(screen-50)/math.max(w,1))
        if scale>=.28 then
            body:DrawStringScaledUTF8(caption,(screen-w*scale)/2,3,scale,scale,KColor(1,1,1,1),0,false)
        end
    end
end)
