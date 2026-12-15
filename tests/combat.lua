-- Run from the repository root. Exercise the live damage listener using mock
-- player rosters, including a second knight with the attacker's exact EBP.
ST_ENTITY, ST_SQUAD, ST_PLAYER = 1, 2, 3
R_ALLY, R_ENEMY = 1, 2
local owner, ally, enemy = {kind=ST_PLAYER}, {kind=ST_PLAYER}, {kind=ST_PLAYER}
PLAYERS = {{id=owner}, {id=ally}, {id=enemy}}
local armies = {[owner]={}, [ally]={}, [enemy]={}}
local units, writes = {}, 0
local p = {id=1, player=owner, entities={}}
PT_Match = {players={p}}
local scans, groups, destroyed = {}, {}, 0
GE_DamageReceived = 17
local listening = false
function Rule_Exists(fn) assert(fn==PT_CombatDamage); return listening end
function Rule_AddGlobalEvent(fn, event)
    assert(fn==PT_CombatDamage and not listening and event==GE_DamageReceived)
    listening = true
end
function Rule_RemoveGlobalEvent(fn)
    assert(fn==PT_CombatDamage and listening)
    listening = false
end

local function spawn(player, name, tags, dx, dz, hp)
    local e = {id=#units+1, kind=ST_ENTITY, player=player, name=name, tags=tags,
        pos={x=40+dx, z=60+dz}, hp=hp or 50, max=100}
    e.squad = {kind=ST_SQUAD, first=e}
    units[e.id] = e
    table.insert(armies[player], e)
    return e
end

function import() end
function scartype(o) return type(o)=="table" and o.kind end
function Squad_GetFirstEntity(s) return s.first end
function Player_ObserveRelationship(p, other)
    assert(p==owner and armies[other])
    return other==enemy and R_ENEMY or R_ALLY
end
function Player_GetAllEntities(player)
    scans[#scans+1] = player
    return assert(armies[player])
end
function EGroup_Create(name)
    assert(not groups[name])
    groups[name] = {name=name}
    return groups[name]
end
function EGroup_Exists(name) return groups[name]~=nil end
function EGroup_FromName(name) return assert(groups[name]) end
function EGroup_Destroy(g)
    assert(groups[g.name]==g)
    groups[g.name] = nil
    destroyed = destroyed+1
end
OT_Player = 0
-- Regression: the proximity API is available but returns no squad members.
function World_GetEntitiesNearPoint(player, g, pos, radius, mask)
    for i=#g,1,-1 do g[i]=nil end
end
function EGroup_Count(g) return #g end
function EGroup_GetEntityAt(g, i) return assert(g[i]) end
function Entity_GetID(e) return assert(e.id) end
function Entity_IsValid(id) return units[id]~=nil and not units[id].invalid end
function Entity_GetPlayerOwner(e) return assert(e.player) end
function Entity_GetSquad(e) return e.squad end
function Entity_FromID(id) return units[id] end
dofile("tests/status_mocks.lua")
function Entity_GetPosition(e) return e.pos end
function Entity_IsOfType(e, tag) return e.tags[tag]==true end
function Entity_IsBuilding(e) return e.tags.building==true end
function Entity_IsAlive(e) return e.hp>0 end
function Entity_IsSpawned(e) return not e.despawned end
function Entity_IsInHold(e) return e.held==true end
function World_OwnsEntity() return false end
function Entity_GetHealth(e) assert(not e.skipHP,e.name); return e.hp end
function Entity_GetHealthMax(e) assert(not e.skipHP,e.name); return e.max end
function Entity_SetHealth(e, fraction)
    assert(fraction>0 and fraction<=1, "expected fractional health")
    e.hp = fraction*e.max
    writes = writes+1
end
function PT_Active(e, key) return key=="vow_of_the_order" and e.vow==true end
function PT_Name(e) return e.name end
local now, indicators = 0, {}
PT_GUID = "pt:"
function Game_GetLocalPlayer() return owner end
function Player_CanSeeEntity(viewer,e) return viewer==owner and not e.hidden end
function World_GetGameTime() return now end
function UI_CreateEntityKickerMessage(e, message, icon)
    if message=="$pt:9814" then
        assert(icon=="icons/races/templar/abilities/knightly_brotherhood")
    elseif message=="$pt:9815" then
        assert(icon=="icons/races/common/upgrades/war_galley_cannon")
    else
        assert(icon=="icons/races/common/abilities/heal")
    end
    assert(not indicators[e], "duplicate floating notice")
    indicators[e] = message
end

local knight = "pt_knight_of_christ_3"
local attacker = spawn(owner, knight, {military=true, knight=true}, 0, 0)
local adjacent = spawn(owner, knight, {knight=true}, 1, 0)
local worker = spawn(owner, "pt_villager", {worker=true}, 0, -8)
local siege = spawn(owner, "pt_ram_3", {siege=true}, -3, 4)
local friend = spawn(ally, "unit_spearman", {military=true}, 2, 2)
local wounded = spawn(ally, "unit_archer", {military=true}, 0, 1, 98)
local victim = spawn(enemy, "unit_archer", {military=true}, 1, 1)
local building = spawn(enemy, "outpost", {building=true}, 1, 0)
local invalid = spawn(owner, knight, {military=true}, 1, 0)
invalid.invalid = true
spawn(owner, "ship", {military=true, ship=true}, 1, 0)
spawn(ally, "boat", {military=true, naval_unit=true}, 1, 0)
spawn(owner, "distant", {military=true}, 6, 6).skipHP = true
spawn(owner, "outside", {worker=true}, 0, 8.01).skipHP = true
spawn(ally, "outside-diagonal", {knight=true}, 4.81, 6.4).skipHP = true
spawn(ally, "no-squad", {military=true}, 1, 0).squad = nil
spawn(owner, "untagged", {}, 1, 0).skipHP = true
spawn(owner, "healthy", {military=true}, 1, 1, 100)
spawn(owner, "keep", {military=true, building=true}, 1, 1)
spawn(owner, "garrisoned", {military=true}, 1, 1).held = true
spawn(owner, "unspawned", {worker=true}, 1, 1).despawned = true
spawn(owner, "dead", {military=true}, 1, 1, 0)
local elite = spawn(ally, "pt_knight_of_christ_4", {military=true, knight=true}, -8, 0)
local eligible = {[adjacent]=true, [worker]=true, [siege]=true, [friend]=true, [wounded]=true, [elite]=true}

dofile("mod/Portuguese/assets/scar/pt/combat.scar")
PT_CombatInit(p)
assert(listening and not p.healGroup)
local function hit(label, event, amount)
    local expected, count = {}, 0
    now, indicators = now+1, {}
    for _, e in ipairs(units) do
        expected[e] = eligible[e] and math.min(e.max, e.hp+amount) or e.hp
        e.gained = expected[e]-e.hp
        if e.gained>0 then count = count+1 end
    end
    writes, scans = 0, {}
    PT_CombatDamage(event)
    if amount==0 then
        assert(#scans==0,label)
    else
        assert(#scans==2 and scans[1]==owner and scans[2]==ally,label)
    end
    for _, e in ipairs(units) do
        assert(math.abs(e.hp-expected[e])<1e-6,
            string.format("%s: %s #%d expected %g, got %g",label,e.name,e.id,expected[e],e.hp))
        local message
        if e.gained>0 and not e.hidden then
            message = "$"..PT_GUID..(e.gained>1.001 and "9813" or "9812")
        end
        assert(indicators[e]==message, label.." incorrect healing indicator for "..e.name)
    end
    assert(writes==count, label.." unexpected health writes")
end

hit("entity owners", {attacker=attacker, victim=victim, attackerOwner=owner, victimOwner=enemy}, 1)
-- Reload an older save, both with and without a surviving scratch group.
p.healGroup = EGroup_Create("eg_pt_heal_1")
PT_CombatRestore()
assert(not p.healGroup and not next(groups) and destroyed==1)
PT_CombatInit(p)
p.healGroup = {name="eg_pt_heal_1"}
PT_CombatRestore()
assert(not p.healGroup and not next(groups) and destroyed==1)
attacker.vow = true
hit("squad Vow and cap", {attacker=attacker.squad, victim=victim}, 2)
attacker.vow = false
friend.hidden = true
local recruit = spawn(ally, "unit_villager", {worker=true}, 0, 2)
eligible[recruit] = true
hit("new allied worker between ticks", {attacker=attacker, victim=victim}, 1)
recruit.pos.x, eligible[recruit] = 50, nil
attacker.name = "pt_knight_of_christ_4"
hit("elite hit after worker leaves", {attacker=attacker, victim=victim}, 1)
attacker.name = knight
hit("repair", {attacker=attacker, victim=victim, isRepairing=true}, 0)
hit("building", {attacker=attacker, victim=building}, 0)
hit("allied victim", {attacker=attacker, victim=friend}, 0)
hit("invalid attacker", {attacker=invalid, victim=victim}, 0)
hit("invalid victim", {attacker=attacker, victim=invalid, victimOwner=enemy}, 0)
hit("missing attacker", {victim=victim}, 0)
hit("empty squad", {attacker={kind=ST_SQUAD}, victim=victim}, 0)
hit("non-knight", {attacker=worker, victim=victim}, 0)
local other = {id=2,player=ally,entities={}}
PT_Match.players[2] = other
PT_CombatInit(other)
assert(not other.healGroup)
PT_CombatCleanup(other)
PT_CombatCleanup(other)
assert(destroyed==1 and listening)
PT_Match.players[2] = nil
listening = false -- The global listener was lost on reload.
PT_CombatRestore()
assert(listening and not next(groups))
hit("restored after early cleanup", {attacker=attacker,victim=victim}, 1)
function PT_Has() return false end
now, indicators = now+0.125, {}
PT_CombatTick(p,now)
local before = adjacent.hp
PT_CombatDamage({attacker=attacker,victim=victim})
assert(not next(indicators) and math.abs(adjacent.hp-before-1)<1e-6)
now = now+1
PT_CombatTick(p,now)
PT_HealIndicator(adjacent,1)
assert(indicators[adjacent])
print("Portuguese Knight of Christ combat healing passed")

-- The mock engine never expires modifiers on its own. Track every live handle.
function Scar_AddInit() end
function Entity_GetBlueprint(e) return PT_GUID..e.name end
dofile("mod/Portuguese/assets/scar/pt/start.scar")
dofile("mod/Portuguese/assets/scar/pt/effects.scar")
attacker.name="pt_reward_knight_of_christ_3"
local nau=spawn(owner,"pt_war_nau_3",{ship=true},0,0)
p.entities={attacker,nau}
p.effects={active={}}
PT_CombatInit(p)
function BP_GetName(bp) return bp end
function World_OwnsSquad() return false end
function PT_Has() return false end
MAT_Entity,MAT_Weapon,MUT_Addition,MUT_Multiplication=1,2,3,4
local applied={}
function Modifier_Create(kind,property,usage,_,value,point)
    return {kind=kind,property=property,usage=usage,value=value,point=point}
end
function Modifier_ApplyToEntity(m,e,duration)
    m.unit,m.duration=e,duration
    applied[#applied+1]=m
    assert(duration==0)
    return {#applied}
end
function Modifier_Remove(handle)
    if type(handle)=="table" then
        for i=#handle,1,-1 do Modifier_Remove(table.remove(handle,i)) end
        return
    end
    local m=assert(applied[handle])
    assert(not m.removed,"modifier removed twice")
    m.removed=true
end
local function stat(e,prop,base)
    for _,m in ipairs(applied) do
        if not m.removed and m.unit==e and m.property==prop then
            if m.usage==MUT_Addition then base=base+m.value else base=base*m.value end
        end
    end
    return base
end
now,indicators=20.125,{}
local vow={executer=attacker.squad,ability="pt:pt_vow_of_the_order"}
local vowCard, anchorCard = "pt:pt_status_vow_of_the_order", "pt:pt_status_anchored_broadside"
assert(not attacker[vowCard] and not nau[anchorCard])
PortugueseMode_AbilityExecuted(vow)
assert(indicators[attacker]=="$pt:9814")
assert(attacker[vowCard] and not adjacent[vowCard])
assert(#applied==2 and PT_Remaining(attacker,"vow_of_the_order")==8)
for i,damage in ipairs({"melee","ranged"}) do
    local m=applied[i]
    assert(m.unit==attacker and m.duration==0 and m.kind==MAT_Entity)
    assert(m.property=="armor_scalar_for_"..damage.."_damage" and m.usage==MUT_Addition and m.value==1)
end
PortugueseMode_AbilityExecuted(vow)
PortugueseMode_AbilityExecuted({executer=nau,ability="pt:pt_anchored_broadside"})
assert(indicators[nau]=="$pt:9815")
assert(#applied==9 and PT_Remaining(nau,"anchored_broadside")==15)
assert(nau[anchorCard])
for i=3,9 do
    local m=applied[i]
    assert(m.unit==nau and m.duration==0 and m.usage==MUT_Multiplication)
    if i==3 then
        assert(m.kind==MAT_Entity and m.property=="speed_maximum_modifier" and m.value==0.7)
    else
        assert(m.kind==MAT_Weapon and m.property=="range_weapon_modifier" and m.value==1.25)
        assert(m.point=="hardpoint_0"..(i-3))
    end
end
p.index={combat={},names={[attacker.id]="stale"}}
hit("live Vow before first combat tick",{attacker=attacker,victim=victim},2)
p.index={combat={attacker,nau},names={[attacker.id]=knight,[nau.id]=nau.name}}
p.entities[3] = worker -- not indexed, must never require a name lookup
local nameLookup = PT_Name
function PT_Name() error("combat tick bypassed cached names") end
PT_CombatTick(p,now)
PT_Name = nameLookup
p.entities[3] = nil
p.index = nil
assert(#applied==9)
assert(stat(attacker,"armor_scalar_for_melee_damage",4)==5 and stat(nau,"speed_maximum_modifier",1)==0.7)
now=28.125
PT_ExpireTimedEffects(now)
assert(not attacker[vowCard] and nau[anchorCard])
assert(stat(attacker,"armor_scalar_for_melee_damage",4)==4 and stat(attacker,"armor_scalar_for_ranged_damage",4)==4)
assert(stat(nau,"speed_maximum_modifier",1)==0.7)
assert(not PT_Active(attacker,"vow_of_the_order") and PT_Active(nau,"anchored_broadside"))
PT_CombatTick(p,now)
assert(not p.combat.vow[attacker.id] and p.combat.anchor[nau.id])
now=35.125
PT_ExpireTimedEffects(now)
assert(not nau[anchorCard])
assert(stat(nau,"speed_maximum_modifier",1)==1)
for _,m in ipairs(applied) do assert(m.removed) end
PT_CombatTick(p,now)
assert(not p.combat.anchor[nau.id] and #applied==9)
print("Portuguese Vow and Anchored Broadside timers passed")

local a=spawn(owner,"pt_monteiro_2",{military=true},-10,0)
local b=spawn(owner,"pt_reward_monteiro_4",{military=true},-11,0)
function Entity_GetWeaponBlueprint() return 0 end
local function strike(e)
    PT_CombatDamage({attacker=e,victim=victim})
    assert(stat(victim,"speed_maximum_modifier",1)==0.85)
end
now=40
strike(a)
strike(b)
now=42
strike(a)
assert(#applied==10)
PT_ExpireTimedEffects(43)
assert(stat(victim,"speed_maximum_modifier",1)==0.85)
PT_ExpireTimedEffects(45)
assert(stat(victim,"speed_maximum_modifier",1)==1 and not next(PT_Match.combatSlows))
now=140
PortugueseMode_AbilityExecuted(vow)
PortugueseMode_AbilityExecuted({executer=nau,ability="pt:pt_anchored_broadside"})
assert(stat(nau,"speed_maximum_modifier",1)==0.7 and stat(attacker,"armor_scalar_for_melee_damage",4)==5)
now=156
PT_CombatTick(p,now)
for _,m in ipairs(applied) do assert(m.removed) end
print("Portuguese non-stacking javelins, explicit expiry and repeat casts passed")

-- Load the actual mode scheduler. Keep the researched naval modifiers alive
-- through a cast and prove only that cast's handles disappear on the fast tick.
function Core_RegisterModule() end
dofile("mod/Portuguese/assets/scar/winconditions/portuguese.scar")
local deliveries=0
function PT_DeliveryTick() deliveries=deliveries+1 end
function PT_Has(_,key) return key=="nau_broadsides" end
now,indicators=250,{}
PT_CombatTick(p,now)
assert(stat(nau,"health_maximum_modifier",100)==120)
PortugueseMode_AbilityExecuted({executer=nau,ability="pt:pt_anchored_broadside"})
now=264.875
PortugueseMode_FastTick()
assert(stat(nau,"speed_maximum_modifier",1)==0.7)
now=265
PortugueseMode_FastTick()
assert(deliveries==2 and stat(nau,"speed_maximum_modifier",1)==1)
assert(stat(nau,"health_maximum_modifier",100)==120)
for _,m in ipairs(applied) do
    if not m.removed then assert(m.property=="health_maximum_modifier" or m.property=="reload_weapon_modifier") end
end
PT_CombatCleanup(p)
assert(not listening and not p.healGroup and not next(groups) and destroyed==1)
for _,m in ipairs(applied) do assert(m.removed) end
print("Portuguese fast rule and permanent naval research isolation passed")
