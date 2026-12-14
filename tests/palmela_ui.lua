-- Localized labels behave like opaque utf8_mt objects until converted.
local viewer, castle, displayed = {}, {}, nil
PT_GUID = "pt:"
local p = {player=viewer, entities={castle}}
PT_Match = {players={p}}
function import() end
function Network_RegisterEvent() end
function Rule_AddGlobalEvent() end
function PT_Name() return "pt_palmela" end
function Entity_GetID() return 1 end
function Entity_IsValid() return true end
function Entity_FromID() return castle end
function Entity_IsAlive() return true end
function Entity_IsUnderConstruction() return false end
function Entity_GetBuildingProgress() return 1 end
function Entity_GetStateModelBool() return true end
function Entity_GetHealth() return 100 end
function World_OwnsEntity() return false end
function Entity_GetPlayerOwner() return viewer end
function Game_GetLocalPlayer() return viewer end
function UI_IsReplay() return false end
function UI_CreateCommand(s) return s end
function UI_CreateDataContext(c) return c end
function UI_AddChild(_,_,_,options)
    assert(options.Xaml:find('Content="{Binding [unit]}"',1,true))
    assert(options.Xaml:find('Text="{Binding [title]}"',1,true))
    displayed=options.DataContext
end
function UI_SetDataContext(_,c) displayed=c end
function Player_GetCurrentPopulation() return 10 end
function Player_GetCurrentPopulationCap() return 10 end
local labels = {"Reconquista","Frontier Rider","Monteiro","Ordenança","Knight of Christ","Espingardeiro","Tip","Population limit"}
local localized = {__concat=function() error("attempt to concatenate a utf8_mt value") end}
function Loc_GetString(key)
    local index = tonumber(key:match("(%d+)$"))-9800
    return setmetatable({value=assert(labels[index])},localized)
end
function Loc_ToAnsi(s) assert(getmetatable(s)==localized) return s.value end
dofile("mod/Portuguese/assets/scar/pt/palmela.scar")
PT_PalmelaInit(p)
PT_PalmelaTick(p,1)
assert(displayed and displayed.title:find("Reconquista",1,true))
assert(displayed.unit:find("Frontier Rider",1,true))
assert(getmetatable(displayed.tip)==localized)
p.palmela.index, p.palmela.value = 3, 1200
PT_PalmelaTick(p,2)
assert(displayed.title:find("Population limit",1,true))
assert(displayed.unit:find("Ordenança",1,true))
print("Portuguese Palmela localization passed")
