-- Localized labels behave like opaque utf8_mt objects until converted.
local viewer, castle, displayed, selected = {}, {}, nil, false
PT_GUID = "pt:"
local p = {player=viewer, entities={castle}}
PT_Match = {players={p}}
function import() end
function Rule_AddGlobalEvent() end
function Player_IsAlive() return true end
function Misc_IsEntitySelected(e) return e == castle and selected end
function BP_GetAbilityBlueprint(s) return s end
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
function UI_Remove() displayed=nil end
function UI_CreateDataContext(c) return c end
function UI_AddChild(_,_,_,options)
    assert(not options.IsHitTestVisible and not options.Xaml:find("<Button",1,true))
    assert(options.Xaml:find('Text="{Binding [unit]}"',1,true))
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
function Loc_ToAnsi(s)
    assert(getmetatable(s)==localized)
    return (s.value:gsub("ç",string.char(231)))
end
dofile("mod/Portuguese/assets/scar/pt/palmela.scar")
PT_PalmelaInit(p)
PT_PalmelaTick(p,1)
assert(not displayed)
selected=true
PT_PalmelaTick(p,2)
assert(displayed and displayed.title:find("Reconquista",1,true))
assert(displayed.unit:find("Frontier Rider",1,true))
p.palmela.value=1200
for i,slug in ipairs({"frontier_rider","monteiro","ordenanca","knight_of_christ","espingardeiro"}) do
    PT_PalmelaAbility(castle,"pt:pt_reconquista_"..slug)
    assert(p.palmela.index==i and p.palmela.value==1200)
    if i > 1 then
        assert((displayed.title:find("Population limit",1,true) ~= nil) == (i <= 3),
            "incorrect full-population warning immediately after selecting "..slug)
    end
end
PT_PalmelaAbility(castle,"pt:pt_reconquista_ordenanca")
PT_PalmelaTick(p,3)
assert(displayed.title:find("Population limit",1,true))
assert(displayed.unit:find("Ordenança",1,true))
selected=false
PT_PalmelaTick(p,4)
assert(not displayed and p.palmela.value==1200)
function Player_GetCurrentPopulation() return 9 end
local queued, accept, tier4 = nil, false, false
PITEM_Spawn="spawn"
p.age=3
function Entity_HasProductionQueue(e) return e==castle end
function Entity_IsProductionQueueAvailable() return true end
function Entity_GetProductionQueueSize() return queued and 1 or 0 end
function Entity_GetProductionQueueItemType(e,i) assert(i==0) return PITEM_Spawn end
function SBP_Exists(key) return true end
function EBP_Exists(key) return true end
function BP_GetSquadBlueprint(key) return key end
function BP_GetEntityBlueprint(key) return key end
function PT_Has(_,key) return tier4 and key=="upgrade_frontier_rider_4" end
function Entity_QueueProductionItemByPBG(e,kind,key)
    assert(not queued and e==castle and kind==PITEM_Spawn)
    if accept then queued=key end
    return accept
end
PT_PalmelaTick(p,5)
assert(not displayed and not queued and p.palmela.value==1200)
accept=true
p.palmela.value=3520
PT_PalmelaTick(p,6)
assert(not displayed and queued=="pt:pt_reward_ordenanca_3" and p.palmela.value==2320)
PT_PalmelaAbility(castle,"pt:pt_reconquista_frontier_rider")
PT_PalmelaTick(p,7)
assert(queued=="pt:pt_reward_ordenanca_3" and p.palmela.value==2320)
queued=nil
PT_PalmelaTick(p,9)
assert(queued=="pt:pt_reward_frontier_rider_2" and p.palmela.value==1320)
p.age,tier4,queued=4,true,nil
PT_PalmelaTick(p,12)
assert(queued=="pt:pt_reward_frontier_rider_4" and p.palmela.value==320)
local rider, squad={},{}
function Entity_GetSquad(e) return squad end
function Squad_GetFirstEntity(s) return rider end
function Entity_GetHealthPercentage(e) return e.health end
function Entity_SetHealth(e,hp) e.health=hp end
function Entity_ConvertBlueprint(e,bp) e.bp,e.health=bp,1 end
function Squad_ConvertBlueprint(s,bp) s.bp=bp end
rider.health=.8
PT_NormalizeReward(p,rider,"frontier_rider")
assert(rider.bp=="pt:pt_frontier_rider_4" and squad.bp==rider.bp and rider.health==.8)

-- The queue wrapper still has zero cost when a reward dies before PT_Refresh.
function Scar_AddInit() end
function BP_GetName(bp) return bp end
function Entity_GetBlueprint(e) return e.bp end
dofile("mod/Portuguese/assets/scar/pt/start.scar")
castle.bp="pt:pt_palmela"
local salt={bp="pt:pt_aveiro"}
function Entity_HasProductionQueue(e) return e==castle or e==salt end
function Entity_QueueProductionItemByPBG(e,kind,key)
    assert(e==salt and kind==PITEM_Spawn and not queued)
    queued=key
    return true
end
for age=1,4 do
    queued,p.age=nil,age
    assert(PT_QueueReward(p,salt,"ordenanca"))
    assert(queued=="pt:pt_reward_aveiro_ordenanca_"..age)
    assert(PT_Name({bp=queued})=="pt_ordenanca_"..age)
    assert(not PT_QueueReward(p,salt,"ordenanca"))
end
queued=nil
ST_ENTITY, R_ENEMY=1,2
function scartype() return ST_ENTITY end
function Core_GetPlayersTableEntry() return true end
function Player_ObserveRelationship() return R_ENEMY end
function Entity_IsBuilding() return false end
function Entity_IsOfType() return false end
local prices={
    frontier_rider={food=50,wood=50}, monteiro={food=30,gold=60},
    ordenanca={}, knight_of_christ={food=80,gold=120}, espingardeiro={food=90,gold=110}
}
function BP_GetEntityBPCost(bp)
    return prices[bp:match("^pt:pt_(.+)_3$")] or {}
end
for slug,value in pairs({frontier_rider=100,monteiro=90,ordenanca=120,knight_of_christ=200,espingardeiro=200}) do
    for _,prefix in ipairs({"pt_reward_","pt_"}) do
        local victim={bp="pt:"..prefix..slug.."_3"}
        local before=p.palmela.value
        PortugueseMode_PalmelaKilled({killer=rider,victimOwner={},victim=victim})
        assert(p.palmela.value==before+value,"wrong credit for "..victim.bp)
    end
end
print("Portuguese Palmela localization, queue and kill credit passed")
