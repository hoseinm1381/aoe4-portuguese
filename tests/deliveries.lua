-- Run from the project root with Lua 5.1 or later. Cargo is sampled per worker.
local owner, opponent, time = {}, {}, 0
local p, entities, reads
ST_ENTITY = "entity"
RT_Food, RT_Wood, RT_Gold, RT_Stone = "food", "wood", "gold", "stone"
function PT_Name(e) return e.name end
function Entity_GetID(e) return e.id end
function Entity_GetPosition(e) return e end
function Entity_IsInHold(e) return e.held end
function Entity_IsAlive(e) return e.health > 0 end
function Entity_IsSpawned(e) return e.spawned end
function Entity_IsValid(id) return entities[id] ~= nil end
function Entity_GetPlayerOwner(e) return e.owner end
function Entity_GetHealth(e) return e.health end
function Entity_IsUnderConstruction(e) return e.progress < 1 end
function Entity_GetBuildingProgress(e) return e.progress end
function Entity_IsOfType(e, key)
    assert(key == "resource_drop_off")
    return e.dropoff
end
function scartype(e) return type(e) == "table" and e.id and ST_ENTITY or nil end
function World_OwnsEntity(e) return e.owner == nil end
function World_GetGameTime() return time end
function Entity_GetResource(e, resource)
    assert(resource == RT_Food or resource == RT_Wood or resource == RT_Gold or resource == RT_Stone)
    reads[#reads + 1] = resource
    return e.cargo[resource] or 0
end
function Entity_GetStateTreeTargeting_EntityTarget(e, kind, key)
    if kind == "statetree_commited_target_type" then
        assert(key == "COMMITTED_RESOURCE_DROPOFF")
        return e.target
    end
    assert(kind == "statetree_entity_target_type" and key == "RESOURCE_DROPOFF")
    return e.active
end

dofile("mod/Portuguese/assets/scar/pt/catalog.scar")
dofile("mod/Portuguese/assets/scar/pt/deliveries.scar")

local function add(name, x)
    local e = {id = #p.entities + 1, name = "pt_" .. name, owner = owner, x = x, z = 0,
        held = false, health = 1, progress = 1, spawned = true, cargo = {},
        dropoff = name ~= "villager" and name ~= "fishing_boat"}
    entities[e.id], p.entities[e.id] = e, e
    return e
end
local function setup()
    p = {player = owner, entities = {}, econ = {cargo = {}, loads = {}, observations = {}, combined = {}}}
    entities = {}
    local site = add("feitoria", 0)
    local salt = add("aveiro", 50)
    local worker = add("villager", 9)
    worker.target, worker.cargo = site, {wood = 10}
    return worker, site, salt
end
local function sample(expected)
    time = time + 0.25
    reads = {}
    PT_SampleCargo(p)
    if expected then
        local actual = table.concat(reads, " ")
        assert(actual == expected, "expected resource reads " .. expected .. ", got " .. actual)
    end
end
local function expect(site, amount, label)
    local actual = p.econ.loads[site.id] or 0
    assert(actual == amount, label .. " expected " .. amount .. ", got " .. actual)
end

for _,case in ipairs({{false,12,10},{false,12.1,0},{true,12,10},{true,12.1,0}}) do
    local worker,site,salt = setup()
    local dest = case[1] and salt or site
    worker.target, worker.x = dest, dest.x + case[2]
    sample()
    worker.cargo = {}
    sample()
    expect(dest,case[3],"receiver footprint")
end
-- The committed target may already have cleared by the first empty sample.
local worker, site, salt = setup()
local mill = add("mill", 14)
worker.active = mill
sample()
sample()
expect(site, 0, "carrying")
worker.cargo, worker.target, worker.active = {}, nil, nil
sample()
expect(site, 10, "first delivery")
expect(salt, 0, "other site")
sample()
sample()
expect(site, 10, "empty worker")
worker.x = -9
worker.cargo = {gold = 7.5}
sample()
worker.cargo = {}
sample()
expect(site, 17.5, "second delivery without a target near a unique site")

-- In range of both structures, only an explicit destination can resolve the tie.
worker.x, worker.target, worker.cargo = 9, 0, {food = 6}
sample()
worker.active, worker.cargo = site, {}
sample()
expect(site, 23.5, "active target on unload")

-- Independent workers can unload in the same sample, including two at one site.
worker, site, salt = setup()
local second, boat = add("villager", -9), add("fishing_boat", 59)
second.target, second.cargo = site, {stone = 12}
boat.target, boat.cargo = salt, {food = 40}
p.econ.gatherers = {worker, second, boat}
sample("food wood food wood gold stone food")
sample("wood stone food")
worker.cargo, second.cargo, boat.cargo = {}, {}, {}
sample()
expect(site, 22, "two workers")
expect(salt, 40, "boat")
sample()
expect(site, 22, "no repeat site credit")
expect(salt, 40, "no repeat boat credit")

-- A zero in the cached kind may be a job change, not a delivery. Empty
-- workers still get sampled and can resume the same resource in one read.
worker, site, salt = setup()
worker.cargo = {}
sample("food wood gold stone")
assert(p.econ.resourceKinds[worker.id] == nil)
worker.cargo = {gold = 3}
sample("food wood gold")
worker.cargo.gold = 6
sample("gold")
worker.cargo = {stone = 7.5}
sample("gold food wood stone")
expect(site, 0, "job change while carrying")
sample("stone")
worker.cargo = {}
sample("stone food wood gold")
sample("stone food wood gold")
expect(site, 7.5, "only the final load counts")
PT_ObserveDelivery(p.econ, site.id, worker.id, "counter", 7.5)
assert(p.econ.combined[site.id] == 7.5)
worker.cargo = {stone = 5}
sample("stone")
worker.cargo = {}
sample("stone food wood gold")
expect(site, 12.5, "resumed after empty samples")
assert(p.econ.combined[site.id] == 12.5)

local function indexReceivers(e, site, salt)
    p.econ.gatherers = {e}
    p.index = {dropoffs = {site, salt}, fortsByID = {[site.id] = site, [salt.id] = salt}}
    p.entities = nil -- Neither indexed path should traverse the full list.
end
worker, site, salt = setup()
mill = add("mill", 14)
indexReceivers(worker, site, salt)
p.index.dropoffs[3] = mill
sample()
worker.target, worker.cargo = nil, {}
sample()
expect(site, 10, "explicit indexed target beside a mill")
worker.cargo = {wood = 4}
sample()
worker.cargo = {}
sample()
expect(site, 10, "indexed mill makes targetless unload ambiguous")
worker.x, worker.cargo = 59, {wood = 8}
sample()
worker.cargo = {}
sample()
expect(salt, 8, "indexed unique targetless unload")

local function reject(label, before, after)
    local e, dest = setup()
    if before then before(e, dest) end
    sample()
    if after then after(e, dest) end
    e.cargo = {}
    sample()
    sample()
    for id, amount in pairs(p.econ.loads) do
        assert(amount == 0, label .. " incorrectly credited " .. amount .. " to " .. id)
    end
end
reject("mining camp", function(e) e.target = add("mining_camp", 14) end,
    function(e) e.target = nil end)
reject("remote target", function(e) e.x = 100 end)
reject("garrison", nil, function(e) e.held = true end)
reject("dead worker", nil, function(e) e.health = 0 end)
reject("unspawned worker", nil, function(e) e.spawned = false end)
reject("converted worker", nil, function(e) e.owner = opponent end)
reject("unfinished site", function(_, dest) dest.progress = 0.5 end)
reject("other player's site", function(_, dest) dest.owner = opponent end)
reject("deleted worker", nil, function(e)
    p.econ.gatherers = {e} -- Cached until the next full economy tick.
    entities[e.id] = nil
    table.remove(p.entities, e.id)
end)
reject("deleted destination", nil, function(e, dest)
    e.target, entities[dest.id] = nil, nil
    table.remove(p.entities, 1)
end)
reject("closer mill with no target", function(e)
    e.target = nil
    add("mill", 14)
end)

local function rejectIndexed(label, change, targetless)
    local e, dest, other = setup()
    indexReceivers(e, dest, other)
    if targetless then e.target = nil end
    sample()
    change(e, dest, other)
    e.cargo = {}
    sample()
    assert(next(p.econ.loads) == nil and next(p.econ.combined) == nil, label)
end
rejectIndexed("unknown explicit target", function(e) e.target = {id = 999} end)
rejectIndexed("changed owner", function(_, dest) dest.owner = opponent end)
rejectIndexed("renamed receiver", function(_, dest) dest.name = "pt_mill" end)
rejectIndexed("destroyed receiver", function(_, dest) entities[dest.id] = nil end)
rejectIndexed("unfinished receiver", function(_, dest) dest.progress = 0.9 end)
rejectIndexed("remote receiver", function(e) e.x = 13 end)
rejectIndexed("two forts without a target", function(_, _, other) other.x = 18 end, true)

-- Each player has an independent cache and receives only their own loads.
worker, site, salt = setup()
local rival = add("villager", 59)
rival.owner, salt.owner, rival.target, rival.cargo = opponent, opponent, salt, {food = 6}
local other = {player = opponent, entities = {rival, salt},
    econ = {gatherers = {rival}, producers = {salt.id}, cargo = {}, loads = {}, observations = {}, combined = {}}}
p.econ.gatherers, p.econ.producers = {worker}, {site.id}
PT_Match = {players = {p, other}}
PT_DeliveryTick()
assert(p.econ.resourceKinds[worker.id] == RT_Wood and not other.econ.resourceKinds[worker.id])
assert(other.econ.resourceKinds[rival.id] == RT_Food and not p.econ.resourceKinds[rival.id])
worker.cargo, rival.cargo = {}, {}
PT_DeliveryTick()
expect(site, 10, "first player")
expect(salt, 0, "other player's receiver")
assert(other.econ.loads[salt.id] == 6 and not other.econ.loads[site.id])

print("Portuguese delivery tests passed")
