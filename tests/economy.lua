-- Offline SCAR simulation. Run from the project root with Lua 5.1 or later.
local time, owner, ui, registered = 0, {}, nil, {}
local entities, resources, upgrades, spawned = {}, {gold=0,food=0,wood=0}, {}, 0
local p = {player=owner, id=1, age=1, entities={}}
PT_Match = {players={p}}
PT_GUID, ST_ENTITY, PITEM_Spawn = "pt:", "entity", "spawn"
GE_UpgradeStart, GE_UpgradeComplete, GE_BuildItemComplete = 1,2,3
-- Reproduce the retail environment that stopped 0.8.2 during PT_EconInit.
GE_ResourceDroppedOff = nil
GE_BuildItemCancelled = 5
RT_Gold, RT_Food, RT_Wood = "gold","food","wood"
MUT_Addition, MUT_Multiplication, MUT_Enable = "add","mul","enable"
MAT_Entity, MAT_Weapon = "entity","weapon"
function import() end
function PT_Name(e) return e.name end
function Entity_GetBlueprint(e) return e.bp or PT_GUID..e.name end
function BP_GetEntityBlueprint(key) return key end
function Entity_ConvertBlueprint() error("never replace a fort") end
function BP_GetUpgradeBlueprint(key) return key end
function Entity_IsHardpointActive(e,i) return e["pt:pt_fort_arrow_"..(i+1)]==true end
function Entity_GetStateModelEntityTarget(e,key)
    assert(key=="last_resource_dropoff_target")
    return e.target
end
function PT_Has(_,key) return upgrades[key] == true end
function PT_Upgrade(_,key) return key end
local housingHandle
function Player_GetCurrentPopulationCap() return housingHandle and 30 or 20 end
function Modify_PlayerPopCap(player, amount, usage)
    assert(not housingHandle and player==owner and amount==10 and usage==MUT_Addition)
    housingHandle={housing=true}
    return housingHandle
end
function PT_QueueReward(_,e,key)
    assert(Player_GetCurrentPopulationCap()==30)
    assert(key=="ordenanca" and e.name=="pt_aveiro")
    spawned=spawned+1
    e.queue[#e.queue+1]="pt:pt_reward_aveiro_ordenanca_2"
    return true
end
function PT_Active(e,key) assert(key=="bell_of_the_feitoria"); return e.bell end
function PT_Remaining(e,key) return e.bell and 10 or 0 end
function Entity_GetFilledHoldSquadSlots(e) return e.housed or 0 end
function Entity_GetID(e) return e.id end
function Entity_FromID(id) return entities[id] end
function Entity_GetSquad(e) return e end
dofile("tests/status_mocks.lua")
function Entity_IsValid(id) return entities[id]~=nil end
function Entity_IsAlive(e) return e.health>0 end
function Entity_GetHealth(e) return e.health end
function Entity_GetHealthPercentage(e) return e.health end
function Entity_SetHealth(e,hp) e.health=hp end
function Entity_GetBuildingProgress(e) return e.progress end
function Entity_IsUnderConstruction(e) return e.progress<1 end
local positions = {}
function Entity_GetPosition(e)
    positions[e.id]=(positions[e.id] or 0)+1
    return e
end
function Entity_GetPlayerOwner() return owner end
function Entity_GetStateModelFloat(e,key) return assert(e[key]) end
function Entity_GetStateModelBool(e,key) return e[key] == true end
function Entity_HasProductionQueue() return true end
function Entity_GetProductionQueueSize(e) return #e.queue end
function Entity_GetProductionQueueItemType(e,i) return e.queue[i+1]=="tech" and "tech" or "spawn" end
function Entity_GetProductionQueueItem(e,i) return e.queue[i+1] end
function Entity_CancelProductionQueueItem(e,i) table.remove(e.queue,i+1) end
function Entity_HasUpgrade(e,key) return e[key]==true end
function Entity_CompleteUpgrade(e,key) e[key]=true end
function Entity_RemoveUpgrade(e,key) e[key]=false end
function Entity_IsOfType(e,key)
    if key=="monastery" then return e.name=="pt_monastery" or e.name=="pt_alcobaca" end
    return key=="economy_building" and e.name=="pt_mill"
end
function World_OwnsEntity() return false end
function World_GetGameTime() return time end
function Player_HasUpgrade(_,key) return upgrades[key]==true end
function Player_CompleteUpgrade(_,key) upgrades[key]=true end
function Player_RemoveUpgrade(_,key) upgrades[key]=false end
function Player_GetUpgradeTimeCost(bp) return bp=="instant" and 0 or 30 end
function Player_AddResource(who,key,amount) assert(who==owner);resources[key]=resources[key]+amount end
function scartype(e) return type(e)=="table" and e.id and ST_ENTITY or nil end
function BP_IsUpgradeOfType(bp,kind)
    return (bp=="age" and kind=="wonder_age_upgrade") or (bp=="outpost" and kind=="emplacement_upgrade")
end
function BP_GetName(bp) return bp end
function Rule_AddGlobalEvent(fn,event)
    assert(type(event)=="number" and event>=0 and event%1==0, "EventRule_AddEvent requires an unsigned integer")
    assert(not registered[fn])
    registered[fn]=event
end
function Rule_RemoveGlobalEvent(fn) assert(registered[fn]);registered[fn]=nil end
function Game_GetLocalPlayer() return owner end
function Misc_IsEntitySelected(e) return e.selected end
-- Match the game's opaque utf8_mt values. Direct concatenation must fail.
local localized = {__concat=function() error("attempt to concatenate a utf8_mt value") end}
function Loc_GetString(s) return setmetatable({key=s}, localized) end
function Loc_ToAnsi(s)
    assert(getmetatable(s)==localized)
    return assert(({["pt:9809"]="Feitoria",["pt:9810"]="Arrows",["pt:9811"]="Aveiro Saltworks",["pt:9816"]="Bell of the Feitoria"})[s.key:sub(2)])
end
function UI_CreateDataContext(data) return data end
local mounts = 0
local function checkFortData(ctx)
    local fields = {rate=true,food=true,wood=true,gold=true,defenses=true}
    for key,value in pairs(ctx) do
        assert(fields[key] and type(value)=="string",key)
        fields[key]=nil
    end
    assert(not next(fields))
end
local function bellSeconds()
    return tonumber(ui.defenses:match("Bell of the Feitoria   (%d+)s$"))
end
function UI_AddChild(_,_,_,config)
    mounts = mounts + 1
    assert(not ui)
    if config.DataContext.research then
        assert(config.Xaml:find("Sintra Palace",1,true) and not config.Xaml:find("[food]",1,true))
        ui=config.DataContext
        return
    end
    for _,name in ipairs({"food","wood","gold"}) do
        assert(config.Xaml:find("pack://application:,,,/WPFGUI;component/icons/resources/resource_"..name.."_icon.png",1,true))
    end
    ui=config.DataContext
    -- Selection alone must never instantiate a hidden timer or size binding.
    checkFortData(ui)
    local bindings=0
    for attr,field in config.Xaml:gmatch('(%w+)="{Binding %[(%w+)%]') do
        assert(attr=="Text" and ui[field])
        bindings=bindings+1
    end
    assert(bindings==5 and not config.Xaml:find("Visibility="))
end
function UI_SetDataContext(_,ctx)
    if not ctx.research then checkFortData(ctx) end
    ui=ctx
end
function UI_Remove() assert(ui);ui=nil end
function Modifier_Create(_,prop,usage,_,amount,slot)
    return {prop=prop..(slot or ""),usage=usage,amount=amount}
end
function Modifier_ApplyToEntity(mod,e,duration)
    if duration and duration > 0 then mod.expires=time+duration end
    assert(not e.fx[mod.prop], "stacked "..mod.prop)
    mod.target=e
    e.fx[mod.prop]=mod
    return mod
end
function Modifier_Remove(handle)
    if handle==housingHandle and handle then housingHandle=nil; return end
    if not handle.prop then for _, child in ipairs(handle) do Modifier_Remove(child) end;return end
    local fx=handle.target.fx
    assert(fx[handle.prop]==handle)
    fx[handle.prop]=nil
end
local function add(name,x)
    local id=#p.entities+1
    local e={id=id,name="pt_"..name,health=1,progress=1,x=x or 0,z=0,fx={},queue={},
        total_resources_deposited=0,Relic_Count=0,Relic_Capacity=3,landmark_active=true}
    entities[id]=e
    p.entities[id]=e
    return e
end
local function tick(n)
    for i=1,n or 1 do
        time=time+1
        for _,e in pairs(entities) do
            for key,fx in pairs(e.fx) do
                if fx.expires and time >= fx.expires then e.fx[key]=nil end
            end
        end
        PT_EconTick(p,time)
    end
end
dofile("mod/Portuguese/assets/scar/pt/deliveries.scar")
local testGuid = PT_GUID
dofile("mod/Portuguese/assets/scar/pt/catalog.scar")
PT_GUID = testGuid
dofile("mod/Portuguese/assets/scar/pt/economy.scar")
PT_EconInit(p)
PT_EconInit(p)
assert(not registered[PT_EconDroppedOff] and not PT_Match.dropListening)
assert(registered[PT_EconResearchStart]==GE_UpgradeStart)
assert(registered[PT_EconResearchComplete]==GE_UpgradeComplete)
assert(registered[PT_EconTrainingComplete]==GE_BuildItemComplete)
local site=add("feitoria")
site.total_resources_deposited=700
site.progress=0.2
tick()
assert(upgrades.cap_reached and resources.gold==0)
site.progress,site.selected=1,true
tick(60)
PT_EconTick(p,time)
local book=p.econ.books[site.id]
assert(book.base==20 and ui.rate=="Feitoria   +20 / 150 per min")
assert(ui.food=="+5" and ui.wood=="+5" and ui.gold=="+10")
assert(ui.rate:find("Feitoria",1,true) and ui.defenses:find("Arrows",1,true))
assert(resources.gold==10 and resources.food==5 and resources.wood==5)
-- Enemy readers need both live selection and vision, with no simulation writes.
local observer, visible = {}, false
function Game_GetLocalPlayer() return observer end
function Player_CanSeeEntity(viewer, e) return viewer==observer and e==site and visible end
tick()
assert(not ui)
visible=true
tick()
assert(ui and ui.rate=="Feitoria   +20 / 150 per min")
visible=false
tick()
assert(not ui)
function Game_GetLocalPlayer() return owner end
assert(not site.bp and site.ordenanca_ready)
local guard="pt:pt_ordenanca_1"
site.queue={guard,"tech",guard,guard}
tick()
assert(#site.queue==2 and site.queue[2]=="tech" and book.base==8 and not site.ordenanca_ready)
table.remove(site.queue,1)
tick()
assert(book.base==20 and site.ordenanca_ready)
site.total_resources_deposited=709
tick()
assert(book.base==20)
for tier,total in ipairs({600,1600,2600}) do
    site.total_resources_deposited=700+total
    tick()
    assert(book.tier==tier and book.base==tier*50)
    assert(book.applied==tier and Entity_IsHardpointActive(site,tier-1))
    assert(not Entity_IsHardpointActive(site,tier))
    assert(#site.queue==1 and site.queue[1]=="tech")
end
site.queue={guard}
tick()
assert(book.base==138 and book.tier==3)
site.queue={}
PT_EconTrainingComplete({player=owner,pbg=guard})
tick()
assert(book.base==138 and book.tier==3)
site.total_resources_deposited=6600
site.bell=true
tick(2)
assert(book.base==150 and site.fx.damage_weapon_modifierhardpoint_03.amount==1.5)
assert(ui.defenses=="Arrows   3/3    |    Bell of the Feitoria   10s")
site.housed=2
tick()
assert(site.fx.range_weapon_modifierhardpoint_08.amount==1.3 and site.fx.damage_weapon_modifierhardpoint_09.amount==1.5)
assert(not site.fx.damage_weapon_modifierhardpoint_10 and site.fx.sight_radius_modifier.amount==1.3)
site.bell=false
site.selected=false
local salt=add("aveiro",25)
salt.landmark_active=false
local guardUnit=add("ordenanca_2",12)
local archer=add("archer_3",12)
local crossbow=add("crossbowman_3",12)
local trader=add("trade_ship",100)
local mill=add("mill",12)
local farm=add("farm",-16)
local farFarm=add("farm",-16.1)
local civilians, excluded = {}, {}
for _,name in ipairs({"capital","town_center","house","dock","monastery","university","alcobaca","sintra","batalha","market","lumber_camp","mining_camp"}) do
    if name~="sintra" and name~="alcobaca" then civilians[#civilians+1]=add(name,12) end
end
for _,name in ipairs({"blacksmith","outpost","barracks","keep","palmela","stable","range","wall","workshop","guimaraes","foundry"}) do
    excluded[#excluded+1]=add(name,12)
end
p.age=2
upgrades.aljubarrota_marksmen,upgrades.feitoria_trade_routes=true,true
tick(3)
assert(not ui and not site.fx.sight_radius_modifier and spawned==1 and not upgrades.cap_reached)
assert(housingHandle)
salt.landmark_active=true
assert(salt.queue[1]=="pt:pt_reward_aveiro_ordenanca_2" and p.econ.books[salt.id].reserved==0)
salt.queue={}
assert(p.econ.books[salt.id].rate==40 and trader.fx.speed_maximum_modifier.amount==1.10)
assert(mill.fx.health_maximum_modifier.amount==1.4)
for _,e in ipairs(civilians) do assert(e.fx.health_maximum_modifier.amount==1.4,e.name) end
for _,e in ipairs(excluded) do assert(not e.fx.health_maximum_modifier,e.name) end
assert(not site.fx.damage_weapon_modifierhardpoint_09)
assert(farm.fx.health_maximum_modifier.amount==1.4 and not next(farFarm.fx))
salt.selected=true
tick()
assert(ui.rate=="Aveiro Saltworks   +40 / 150 per min" and ui.gold=="+20")
salt.selected=false
assert(guardUnit.fx.damage_weapon_modifierhardpoint_01.amount==2)
assert(guardUnit["pt:pt_status_guard"] and mill["pt:pt_status_health"])
assert(archer["pt:pt_status_marks"] and crossbow["pt:pt_status_marks"])
assert(not farFarm["pt:pt_status_health"] and not trader["pt:pt_status_trade"])
assert(archer.fx.armor_scalar_for_ranged_damage.amount==2)
local bowTime=0.75+0.75*archer.fx.reload_weapon_modifierhardpoint_01.amount
local crossbowTime=0.25+1.75*crossbow.fx.reload_weapon_modifierhardpoint_01.amount
assert(math.abs(1.5/bowTime-1.15)<0.00001 and math.abs(2/crossbowTime-1.15)<0.00001)
site.queue={guard}
salt.queue={guard}
tick()
site.queue={}
PT_EconCancelled({player=owner,pbg=guard})
salt.queue={}
PT_EconTrainingComplete({player=owner,pbg=guard})
tick()
assert(p.econ.books[salt.id].base==28 and book.base==150)
salt.queue={guard}
tick()
salt.total_resources_deposited=440
tick()
assert(p.econ.books[salt.id].base==38 and p.econ.books[salt.id].tier==0)
salt.queue={}
tick()
assert(p.econ.books[salt.id].base==50 and p.econ.books[salt.id].tier==1)
assert(Entity_IsHardpointActive(salt,0) and book.applied==3)
-- Moving units are checked every tick. Static geometry is cached even
-- for a civilian building outside the radius. Foundations do not qualify.
local nearReads, farReads = positions[mill.id], positions[farFarm.id]
tick(3)
assert(positions[mill.id]==nearReads and positions[farFarm.id]==farReads)
-- Six tiles (24 metres) from Aveiro. Both effects end immediately beyond it.
guardUnit.x,archer.x=49,49
tick()
assert(guardUnit["pt:pt_status_guard"] and archer["pt:pt_status_marks"])
guardUnit.x,archer.x=49.01,49.01
tick()
assert(not guardUnit["pt:pt_status_guard"] and not archer["pt:pt_status_marks"])
guardUnit.x,archer.x=12,12
tick()
assert(guardUnit["pt:pt_status_guard"] and archer["pt:pt_status_marks"])
guardUnit.x,archer.x,mill.progress=70,70,0.5
tick()
assert(not next(guardUnit.fx) and not next(archer.fx) and not next(mill.fx))
assert(not guardUnit["pt:pt_status_guard"] and not archer["pt:pt_status_marks"] and not mill["pt:pt_status_health"])
assert(crossbow["pt:pt_status_marks"])
mill.progress=1
tick()
assert(mill["pt:pt_status_health"] and positions[mill.id]==nearReads+1)
local edge=add("house",40)
tick()
assert(edge["pt:pt_status_health"])
salt.progress=0
tick()
assert(not housingHandle)
assert(not edge["pt:pt_status_health"] and not next(edge.fx))
assert(mill["pt:pt_status_health"])
salt.progress=1
tick()
assert(edge["pt:pt_status_health"])
for _,name in ipairs({"manual","age","instant","outpost"}) do
    local event={executer=site,upgrade=name}
    PT_EconResearchStart(event)
    PT_EconResearchComplete(event)
    PT_EconResearchComplete(event)
end
local abbey=add("alcobaca")
local ordinary=add("monastery")
ordinary.Relic_Count=2
tick()
assert(book.rate==150)
for count=1,3 do
    abbey.Relic_Count=count
    tick()
    assert(book.rate==150+7.5*count and book.limit==book.rate)
end
abbey.Relic_Count=4
tick()
assert(abbey.fx.health_maximum_modifier.amount==1.4)
assert(book.rate==172.5)
local palace=add("sintra")
palace.selected=true
tick()
assert(palace.fx.health_maximum_modifier.amount==1.4)
assert(book.rate==174 and p.econ.researched==1)
assert(ui.count==1 and ui.bonus=="Feitoria income and limit   +1%")
local hiddenViewer={}
function Game_GetLocalPlayer() return hiddenViewer end
function Player_CanSeeEntity() return false end
tick()
assert(not ui)
function Game_GetLocalPlayer() return owner end
tick()
assert(ui.count==1)
local defense={executer=site,upgrade="outpost"}
PT_EconResearchStart(defense)
PT_EconResearchComplete(defense)
tick()
assert(ui.count==1)
palace.selected=false
abbey.Relic_Count=0
salt.progress=0.5
tick()
assert(not ui)
assert(book.rate==151.5 and trader.fx.speed_maximum_modifier.amount==1.05)
site.selected=true
tick()
assert(ui.rate=="Feitoria   +151.5 / 151.5 per min")
site.selected=false
palace.selected=true
tick()
assert(ui.count==1)
palace.selected=false
salt.progress=1
tick()
assert(spawned==1)
p.age=3
local fractional=add("feitoria",100)
add("feitoria",150)
tick()
fractional.selected=true
fractional.total_resources_deposited=10
tick()
assert(ui.rate=="Feitoria   +20.705 / 151.5 per min")
assert(upgrades.cap_reached)
upgrades.royal_charters=true
tick()
assert(not upgrades.cap_reached)
-- The reported case: a static building counter with real worker deliveries.
local mine=add("mining_camp",190)
local worker=add("villager",190)
local dest=add("feitoria",210)
worker.target,worker.total_resources_deposited=mine,4000
tick()
local delivered=p.econ.books[dest.id]
assert(delivered.base==20 and not dest.bp)
worker.target=dest
tick()
assert(delivered.base==20)
worker.total_resources_deposited=4009
tick()
assert(delivered.base==20 and delivered.remainder==9)
worker.total_resources_deposited=4010
tick()
assert(delivered.base==20.5)
-- Delayed building reports must not duplicate those ten, even without events.
dest.total_resources_deposited=10
tick()
assert(delivered.base==20.5)
dest.queue={guard,"tech"}
dest.housed=3
tick()
worker.total_resources_deposited=8000
tick()
assert(delivered.base==150 and delivered.credited==4000 and delivered.applied==3)
assert(dest.housed==3 and #dest.queue==2 and dest.queue[1]==guard and dest.queue[2]=="tech")
-- Feed an unloading worker into the production economy, with both native
-- cumulative counters frozen and no GE_ResourceDroppedOff.
dofile("mod/Portuguese/assets/scar/pt/deliveries.scar")
RT_Stone="stone"
function Entity_GetResource(e,rt) return rt==RT_Gold and (e.gold or 0) or 0 end
function Entity_GetStateTreeTargeting_EntityTarget(e) return e.receiving end
function Entity_IsSpawned() return true end
function Entity_IsInHold() return false end
local port=add("feitoria",300)
worker.x,worker.receiving,worker.gold=309,port,10
tick()
PT_DeliveryTick()
worker.gold=0
PT_DeliveryTick()
tick()
assert(p.econ.books[port.id].base==20.5)
port.total_resources_deposited=10
tick()
assert(p.econ.books[port.id].base==20.5)
local alternate=add("villager",309)
alternate.target,alternate.total_resources_deposited=port,10
tick()
assert(p.econ.books[port.id].base==21)
worker.target,worker.total_resources_deposited=port,8010
tick()
assert(p.econ.books[port.id].base==21) -- delayed report by original worker
-- Sweep invalid worker and research IDs without dropping a live worker, a
-- temporarily absent ID, a site's historical credits or Sintra progress.
local state=p.econ
local total,credited,research=state.combined[port.id],state.books[port.id].credited,state.researched
local retired=alternate.id
state.resourceKinds[retired]=RT_Gold
state.researching[retired]="cancelled"
state.researching[port.id]="ongoing"
p.entities[retired]=nil
state.nextSweep=time+1
tick()
assert(state.observations[port.id][retired] and state.resourceKinds[retired]==RT_Gold)
entities[retired]=nil
time=time+30
tick()
assert(not state.observations[port.id][retired] and not state.resourceKinds[retired])
assert(not state.researching[retired] and state.researching[port.id]=="ongoing")
assert(state.observations[port.id][worker.id] and state.resourceKinds[worker.id]==RT_Gold)
assert(state.combined[port.id]==total and state.books[port.id].credited==credited and state.researched==research)
PT_EconCleanup(p)
assert(not next(registered) and not next(trader.fx))

-- Also exercise a runtime that exports the optional event.
GE_ResourceDroppedOff=4
p.entities={}
PT_EconInit(p)
assert(registered[PT_EconDroppedOff]==4 and PT_Match.dropListening)
local second=add("feitoria",250)
local carrier=add("villager",250)
carrier.target,carrier.total_resources_deposited=second,600
PT_EconDroppedOff({entity=carrier,target=second,amount=600})
tick()
assert(p.econ.books[second.id].base==50 and Entity_IsHardpointActive(second,0))
dofile("mod/Portuguese/assets/scar/pt/effects.scar")
p.effects={active={}}
local notices=0
local markers, count = {}, 0
HPAT_Hint=123
function HintPoint_Add(e,visible,text,height,kind,icon,priority,fog)
    assert(not markers[e.id] and visible and kind==123 and fog==false)
    assert(height==8 and icon==nil and text=="$pt:9816")
    count=count+1
    markers[e.id]=true
    return e.id
end
function HintPoint_Remove(id) assert(markers[id]);markers[id]=nil end
function BP_GetAbilityBlueprint(key) return key end
function UI_CreateEntityKickerMessage(e, message, icon)
    assert(message=="$pt:9816" and icon=="icons/xbox/bell")
    notices=notices+1
end
local action={ability="pt:pt_bell_of_the_feitoria",executer=second}
time=time+0.125
second.housed=1
second.selected=true
tick()
local before=mounts
PT_BuildingAbility(action,{id=second.id})
PortugueseMode_AbilityExecuted(action)
assert(notices==1 and PT_Remaining(second,"bell_of_the_feitoria")==10)
assert(not second["pt:pt_status_bell_of_the_feitoria"] and count==0)
assert(second.fx.sight_radius_modifier and not bellSeconds())
time=time+0.125
PT_ExpireBells(p,time)
assert(bellSeconds() and mounts==before)
assert(second["pt:pt_status_bell_of_the_feitoria"])
assert(count==1 and markers[second.id] and bellSeconds()==10)
assert(second.fx.damage_weapon_modifierhardpoint_01.amount==1.5)
assert(second.fx.range_weapon_modifierhardpoint_08.amount==1.3)
assert(not second.fx.damage_weapon_modifierhardpoint_02)
assert(not second.fx.range_weapon_modifierhardpoint_08.expires)
time=time+7.875
PT_ExpireBells(p,time)
assert(count==1 and markers[second.id] and bellSeconds()==2)
time=time+1.875
PT_ExpireBells(p,time)
assert(second.fx.range_weapon_modifierhardpoint_08)
assert(count==1 and markers[second.id] and bellSeconds()==1)
time=time+0.125
PT_ExpireBells(p,time)
assert(not next(markers) and not bellSeconds())
assert(not second["pt:pt_status_bell_of_the_feitoria"])
assert(not second.fx.sight_radius_modifier and not second.fx.damage_weapon_modifierhardpoint_01)
assert(not PT_Active(second,"bell_of_the_feitoria") and not second.fx.range_weapon_modifierhardpoint_08)
time=time+60
PortugueseMode_AbilityExecuted(action)
assert(count==1 and mounts==before and not bellSeconds())
PT_ExpireBells(p,time)
assert(count==2 and bellSeconds()==10)
-- Reproduce the stale world label when the slower economy tick runs first.
second.housed=2
tick()
PT_ExpireBells(p,time)
assert(count==2 and markers[second.id] and bellSeconds()==9)
time=time+8
tick()
assert(not next(markers) and not bellSeconds() and not second.fx.sight_radius_modifier)
PT_ExpireBells(p,time)
assert(mounts==before and not bellSeconds())
assert(not next(markers) and not second["pt:pt_status_bell_of_the_feitoria"])
time=time+60
PortugueseMode_AbilityExecuted(action)
second.selected=false
local salt=add("aveiro",450)
salt.selected=true
tick()
local canSee=false
local observer={}
function Game_GetLocalPlayer() return observer end
function Player_CanSeeEntity(_,e) return e==salt and canSee end
PortugueseMode_AbilityExecuted({ability=action.ability,executer=salt})
PT_ExpireBells(p,time)
assert(not next(markers) and not ui and salt.fx.sight_radius_modifier)
canSee=true
PT_ExpireBells(p,time)
assert(markers[salt.id] and bellSeconds()==10 and ui.rate:find("Aveiro"))
canSee=false
PT_ExpireBells(p,time)
assert(not next(markers) and not ui)
function Game_GetLocalPlayer() return owner end
PT_ExpireBells(p,time)
assert(markers[salt.id] and markers[second.id])
entities[salt.id]=nil
PT_ExpireBells(p,time)
assert(not markers[salt.id] and not ui and markers[second.id])
PT_EconCleanup(p)
assert(not next(markers))
assert(not next(registered) and not PT_Match.dropListening)

-- Use the production index for the full selected/unselected Bell matrix.
function Scar_AddInit() end
function Player_GetAllEntities() return p.entities end
function EGroup_Count(g) return #g end
function EGroup_GetEntityAt(g,i) return g[i] end
dofile("mod/Portuguese/assets/scar/pt/start.scar")
local function checkBell(siteName, garrison, selected, level, globalFirst)
    entities,p.entities,p.effects,notices,count={},{},{active={}},0,0
    PT_EconInit(p)
    local e=add(siteName,0)
    e.housed,e.selected=garrison,selected
    local house=add("house",10)
    PT_Refresh(p)
    tick()
    assert(house["pt:pt_status_health"])
    p.econ.books[e.id].tier=level
    tick()
    -- Regression: selecting a newly completed site and waiting without
    -- activating Bell must display only income, resource split and arrows.
    if selected then
        local first=mounts
        tick(12)
        assert(mounts==first and ui.defenses=="Arrows   "..level.."/3")
        assert(not next(markers) and not e.fx.sight_radius_modifier)
        e.selected=false
        tick()
        assert(not ui)
        e.selected=true
        tick()
        assert(ui and not bellSeconds())
    end
    local mounted=mounts
    local request={ability=action.ability,executer=e}
    if globalFirst then PortugueseMode_AbilityExecuted(request) end
    PT_BuildingAbility(request,{id=e.id})
    if not globalFirst then PortugueseMode_AbilityExecuted(request) end
    assert(notices==1 and count==0 and e.fx.sight_radius_modifier)
    assert(not e["pt:pt_status_bell_of_the_feitoria"])
    for step=1,80 do
        time=time+0.125
        PT_ExpireBells(p,time)
        if step%8==0 then
            PT_Refresh(p)
            PT_EconTick(p,time)
        end
        assert(mounts==mounted)
        if step<80 then
            assert(count==1 and markers[e.id] and e["pt:pt_status_bell_of_the_feitoria"])
            if selected then assert(bellSeconds()==math.ceil(10-step/8)) end
        end
    end
    assert(not next(markers) and not next(e.fx) and not e["pt:pt_status_bell_of_the_feitoria"])
    assert(not ui or ui.defenses=="Arrows   "..level.."/3")
    PT_EconCleanup(p)
    assert(not ui and not next(registered) and not next(house.fx))
end
for _,siteName in ipairs({"feitoria","aveiro"}) do
    for _,garrison in ipairs({0,1,8}) do
        for _,selected in ipairs({false,true}) do
            for _,level in ipairs({0,3}) do
                checkBell(siteName,garrison,selected,level,true)
                checkBell(siteName,garrison,selected,level,false)
            end
        end
    end
end
print("Portuguese Bell 48 indexed activation and expiry cases passed")
-- The current owner already ran its aura pass. The outgoing player's
-- cleanup must leave the current owner's identical guard marker alone.
entities,p.entities,p.effects={},{},{active={}}
PT_EconInit(p)
local source=add("aveiro",0)
local converted=add("ordenanca_2",12)
PT_Refresh(p)
tick()
assert(converted["pt:pt_status_guard"])
-- One stationary guard, two overlapping sources and all four Ages.
local overlap=add("feitoria",24)
for age,tech in ipairs({"dark_age","feudal_age","castle_age","imperial_age"}) do
    upgrades[tech]=true
    PT_Refresh(p)
    tick()
    assert(p.age==age and converted.fx.damage_weapon_modifierhardpoint_01.amount==age)
    converted.name="pt_ordenanca_"..age
    PT_Refresh(p)
    tick(2)
    assert(converted.fx.damage_weapon_modifierhardpoint_01.amount==age)
    assert(converted.fx.armor_scalar_for_melee_damage.amount==1)
    assert(converted.fx.armor_scalar_for_ranged_damage.amount==1)
    assert(converted["pt:pt_status_guard"])
end
table.remove(p.entities)
entities[overlap.id]=nil
local incoming={player={},econ={auras={[converted.id]={kind="guard"}}}}
PT_Match.players[2]=incoming
function Entity_GetPlayerOwner(e) return e==converted and incoming.player or owner end
table.remove(p.entities)
PT_Refresh(p)
tick()
assert(not next(converted.fx) and converted["pt:pt_status_guard"])
PT_Match.players[2]=nil
PortugueseMode_AbilityExecuted({ability=action.ability,executer=source})
PT_ExpireBells(p,time)
assert(source["pt:pt_status_bell_of_the_feitoria"])
source.progress=0
tick()
assert(not next(source.fx) and not source["pt:pt_status_bell_of_the_feitoria"])
PT_EconCleanup(p)
assert(not housingHandle)
print("Portuguese economy simulation passed")
