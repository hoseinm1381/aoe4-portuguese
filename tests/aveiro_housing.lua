-- Drive the live landmark effects with two independent Portuguese players.
function import() end
dofile("mod/Portuguese/assets/scar/pt/effects.scar")

local function player(id)
    return {player=id, index={effects={}, names={}}}
end
local a, b = player(1), player(2)
PT_Match = {players={a,b}}
local entities = {}
local function add(p, id, name)
    local e = {id=id, progress=1, active=true, hp=5000, building=false}
    entities[id], p.index.names[id] = e, name
    table.insert(p.index.effects, e)
    return e
end
function Entity_GetID(e) return e.id end
function Entity_IsValid(id) return entities[id] ~= nil end
function Entity_FromID(id) return entities[id] end
function Entity_IsUnderConstruction(e) return e.building end
function Entity_GetBuildingProgress(e) return e.progress end
function Entity_GetHealth(e) return e.hp end
function Entity_GetStateModelBool(e, key)
    assert(key == "landmark_active")
    return e.active
end
function PT_Has() return false end
function PT_CombatInit() end
function PT_CombatTick() end
function PT_CombatCleanup() end
function Rule_AddGlobalEvent() end
function Rule_RemoveGlobalEvent() end
function Rule_AddEntityEvent() end
function Rule_RemoveEntityEvent() end

MAT_Player, MUT_Addition = "player", "addition"
local handles, active, applied = {}, {0,0}, {0,0}
function Modifier_Create(kind, property, usage, exclusive, amount, target)
    assert(kind == MAT_Player and property == "personnel_cap_player_modifier")
    assert(usage == MUT_Addition and exclusive == false and amount == 10 and target == "")
    return {amount=amount}
end
function Modifier_ApplyToPlayer(modifier, id, duration)
    assert(duration == 0 and active[id] == 0, "stacked Aveiro housing")
    active[id], applied[id] = modifier.amount, applied[id]+1
    handles[modifier] = id
    return modifier
end
function Modifier_Remove(handle)
    local id = assert(handles[handle], "stale housing handle")
    active[id], handles[handle] = active[id]-handle.amount, nil
end

local now = 0
local function tick(first, second)
    now = now+1
    PT_EffectsTick(a, now)
    PT_EffectsTick(b, now)
    assert(active[1] == first and active[2] == second, "incorrect housing at tick "..now)
end
PT_EffectsInit(a)
PT_EffectsInit(b)
add(a, 1, "pt_feitoria")
local salt = add(a, 2, "pt_aveiro")
add(b, 3, "pt_aveiro")
salt.building = true
tick(0, 10)
salt.building, salt.progress = false, 0.99
tick(0, 10)
salt.progress = 1
tick(10, 10)
for i=1,10 do tick(10, 10) end
salt.hp = 700
tick(10, 10)
salt.hp = 5000
tick(10, 10)
assert(applied[1] == 1, "repair re-applied housing")
salt.active = false
tick(0, 10)
salt.hp, salt.active = 0, true
tick(0, 10)
salt.hp, salt.building, salt.progress = 100, true, 0.2
tick(0, 10)
salt.hp, salt.building, salt.progress = 5000, false, 1
tick(10, 10)
tick(10, 10)
assert(applied[1] == 2, "rebuild should restore housing exactly once")
entities[2], a.index.names[2], a.index.effects[2] = nil, nil, nil
tick(0, 10)
add(a, 4, "pt_aveiro")
tick(10, 10)
PT_EffectsCleanup(a)
PT_EffectsCleanup(a)
assert(active[1] == 0 and active[2] == 10 and applied[2] == 1)
PT_EffectsCleanup(b)
assert(active[2] == 0 and next(handles) == nil)
print("Aveiro housing lifecycle and player isolation passed")
