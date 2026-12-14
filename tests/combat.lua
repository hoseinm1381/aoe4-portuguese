-- Run from the repository root. Exercise the live damage listener using mock
-- player rosters, including a second knight with the attacker's exact EBP.
ST_ENTITY, ST_SQUAD, ST_PLAYER = 1, 2, 3
R_ALLY, R_ENEMY = 1, 2
local owner, ally, enemy = {kind=ST_PLAYER}, {kind=ST_PLAYER}, {kind=ST_PLAYER}
PLAYERS = {{id=owner}, {id=ally}, {id=enemy}}
local armies = {[owner]={}, [ally]={}, [enemy]={}}
local units, writes = {}, 0
PT_Match = {players={{id=1, player=owner, combat={}, entities={}}}, combatSlows={}}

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
function Player_GetAllEntities(p) return assert(armies[p]) end
function EGroup_Count(g) return #g end
function EGroup_GetEntityAt(g, i) return assert(g[i]) end
function Entity_GetID(e) return assert(e.id) end
function Entity_IsValid(id) return units[id]~=nil and not units[id].invalid end
function Entity_GetPlayerOwner(e) return assert(e.player) end
function Entity_GetSquad(e) return e.squad end
function Entity_GetPosition(e) return e.pos end
function Entity_IsOfType(e, tag) return e.tags[tag]==true end
function Entity_IsBuilding(e) return e.tags.building==true end
function Entity_IsAlive(e) return e.hp>0 end
function Entity_IsSpawned(e) return not e.despawned end
function Entity_IsInHold(e) return e.held==true end
function World_OwnsEntity() return false end
function Entity_GetHealth(e) return e.hp end
function Entity_GetHealthMax(e) return e.max end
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
function UI_CreateEntityKickerMessage(e, message)
    assert(not indicators[e], "duplicate healing indicator")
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
spawn(owner, "distant", {military=true}, 6, 6)
spawn(owner, "outside", {worker=true}, 0, 8.01)
spawn(owner, "healthy", {military=true}, 1, 1, 100)
spawn(owner, "keep", {military=true, building=true}, 1, 1)
spawn(owner, "garrisoned", {military=true}, 1, 1).held = true
spawn(owner, "unspawned", {worker=true}, 1, 1).despawned = true
spawn(owner, "dead", {military=true}, 1, 1, 0)
local eligible = {[adjacent]=true, [worker]=true, [siege]=true, [friend]=true, [wounded]=true}

dofile("mod/Portuguese/assets/scar/pt/combat.scar")
local function hit(label, event, amount)
    local expected, count = {}, 0
    now, indicators = now+1, {}
    for _, e in ipairs(units) do
        expected[e] = eligible[e] and math.min(e.max, e.hp+amount) or e.hp
        e.gained = expected[e]-e.hp
        if e.gained>0 then count = count+1 end
    end
    writes = 0
    PT_CombatDamage(event)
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
attacker.vow = true
hit("squad Vow and cap", {attacker=attacker.squad, victim=victim}, 2)
attacker.vow = false
friend.hidden = true
hit("fallback owners", {attacker=attacker, victim=victim}, 1)
hit("repair", {attacker=attacker, victim=victim, isRepairing=true}, 0)
hit("building", {attacker=attacker, victim=building}, 0)
hit("allied victim", {attacker=attacker, victim=friend}, 0)
hit("invalid attacker", {attacker=invalid, victim=victim}, 0)
hit("invalid victim", {attacker=attacker, victim=invalid, victimOwner=enemy}, 0)
hit("missing attacker", {victim=victim}, 0)
hit("empty squad", {attacker={kind=ST_SQUAD}, victim=victim}, 0)
hit("non-knight", {attacker=worker, victim=victim}, 0)
print("Portuguese Knight of Christ combat healing passed")
