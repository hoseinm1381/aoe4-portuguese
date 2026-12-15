-- Exercise the production economy scan and native cap contract for two players.
function import() end
dofile("mod/Portuguese/assets/scar/pt/economy.scar")
PT_Catalog = {fortHalfWidth={pt_aveiro=8}}
local function player(id)
    return {player=id, age=2, entities={}, econ={books={}, workers={}, events={}, loads={},
        combined={}, balance=0, auras={}, observations={}, carriers={}, resourceKinds={},
        cargo={}, researched=0, researching={}, nextSweep=1000}}
end
local a, b = player(1), player(2)
PT_Match = {players={a,b}}
local entities = {}
local function add(p,id)
    local e = {id=id, progress=1, active=true, hp=5000, building=false}
    entities[id]=e
    table.insert(p.entities,e)
    return e
end
function PT_Name() return "pt_aveiro" end
function PT_Active() return false end
function PT_Remaining() return 0 end
function PT_Upgrade() end
function PT_QueueReward(p)
    assert(Player_GetCurrentPopulationCap(p.player, CT_Personnel) == 30)
    return true
end
function Entity_GetHealthPercentage(e) return e.hp/5000 end
function Entity_GetStateModelFloat() return 0 end
function Entity_HasProductionQueue() return false end
function Entity_GetPosition() return {x=0,z=0} end
function Game_GetLocalPlayer() end
function Player_AddResource() end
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
MUT_Addition, CT_Personnel = "addition", "personnel"
local handles, active, applied = {}, {0,0}, {0,0}
function Player_GetCurrentPopulationCap(id, kind)
    assert(kind==CT_Personnel)
    return 20+active[id]
end
function Modify_PlayerPopCap(id,amount,usage)
    assert(usage==MUT_Addition and amount==10 and active[id]==0)
    local modifier={amount=amount}
    active[id], applied[id] = amount, applied[id]+1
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
    PT_EconTick(a, now)
    PT_EconTick(b, now)
    assert(active[1] == first and active[2] == second, "incorrect housing at tick "..now)
end
local salt = add(a, 2)
add(b, 3)
salt.building = true
tick(0, 10)
salt.building, salt.progress = false, 0.99
tick(0, 10)
salt.progress, salt.active = 1, false
tick(10, 10)
salt.hp=3000
tick(10, 10)
salt.active=true
for i=1,10 do tick(10, 10) end
salt.hp = 700
tick(10, 10)
salt.hp = 5000
tick(10, 10)
assert(applied[1] == 1, "repair re-applied housing")
salt.active, salt.hp = false, 1
tick(0, 10)
salt.hp, salt.active = 0, true
tick(0, 10)
salt.hp, salt.building, salt.progress = 100, true, 0.2
tick(0, 10)
salt.hp, salt.building, salt.progress = 5000, false, 1
tick(10, 10)
tick(10, 10)
assert(applied[1] == 2, "rebuild should restore housing exactly once")
entities[2], a.entities = nil, {}
tick(0, 10)
add(a, 4)
tick(10, 10)
PT_EconCleanup(a)
PT_EconCleanup(a)
assert(active[1] == 0 and active[2] == 10 and applied[2] == 1)
PT_EconCleanup(b)
assert(active[2] == 0 and next(handles) == nil)
print("Aveiro housing lifecycle and player isolation passed")
