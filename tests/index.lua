-- Drive the live snapshot and its building consumers with an unsorted observer.
function import() end
function Scar_AddInit() end
local root = "mod/Portuguese/assets/scar/pt/"
dofile(root .. "catalog.scar")
dofile(root .. "start.scar")
dofile(root .. "economy.scar")
dofile(root .. "effects.scar")
dofile(root .. "palmela.scar")

local owned, byID = {}, {}
local function add(id, name, dropoff)
    local e = {id=id, bp=PT_GUID .. "pt_" .. name, dropoff=dropoff, hp=0.7}
    owned[#owned+1], byID[id] = e, e
    return e
end
local knight = add(30, "reward_knight_of_christ_3")
knight.squad = {first=knight}
add(12, "war_nau_3")
add(11, "naval_combat_warship_4")
add(6, "knight_of_christ_3")
add(9, "fishing_boat")
add(2, "villager")
add(14, "feitoria")
add(5, "aveiro", true)
add(24, "guimaraes")
add(25, "foundry")
add(3, "palmela")
add(15, "reward_aveiro_ordenanca_2") -- Squad unavailable until the following tick.
add(16, "trade_ship")
add(13, "trader")
add(19, "crossbowman_3")
add(10, "archer_2")
add(20, "monk_3")
add(21, "barracks", true) -- Native drop-off tag outside the civilian set.
add(22, "villager").dead = true
add(23, "palmela").invalid = true
local civilian = {"alcobaca","sintra","monastery","farm","mill","lumber_camp","mining_camp",
                  "market","house","university","capital","town_center","dock","batalha"}
for i = #civilian, 1, -1 do add(40+i, civilian[i], civilian[i] == "mill") end
owned[#owned+1] = 0

local idReads, bpReads = 0, 0
function Player_GetAllEntities() return owned end
function EGroup_Count(g) return #g end
function EGroup_GetEntityAt(g, i) return g[i] end
function Entity_GetID(e) idReads = idReads + 1 return e.id end
function Entity_IsValid(id) return byID[id] and not byID[id].invalid end
function Entity_IsAlive(e) return not e.dead end
function Entity_FromID(id) return byID[id] end
function Entity_IsOfType(e, tag) assert(tag == "resource_drop_off") return e.dropoff end
function Entity_GetBlueprint(e)
    assert(not e.invalid and not e.dead)
    bpReads = bpReads + 1
    return e.bp
end
function BP_GetName(bp) return bp end
function BP_GetUpgradeBlueprint(key) return key end
function Player_HasUpgrade(_, key)
    return key == "imperial_age" or key == PT_GUID .. "pt_upgrade_knight_of_christ_4"
end
function Entity_GetSquad(e) return e.squad end
function Squad_GetFirstEntity(s) return s.first end
function EBP_Exists() return true end
function SBP_Exists() return true end
function BP_GetEntityBlueprint(key) return key end
function BP_GetSquadBlueprint(key) return key end
function Entity_GetHealthPercentage(e) return e.hp end
function Entity_SetHealth(e, hp) e.hp = hp end
function Entity_ConvertBlueprint(e, bp) e.bp, e.hp = bp, 1 end
function Squad_ConvertBlueprint(s, bp) s.bp = bp end

local p = {player=1, palmela={value=0,index=1}, econ={freeGuard=true},
           effects={active={}, groups={}, buildings={}}}
PT_Refresh(p)
local index = p.index
assert(idReads == #owned - 1 and bpReads == #owned - 3 and #p.entities == bpReads)
for i = 2, #p.entities do assert(p.entities[i-1].id < p.entities[i].id) end
assert(index.names[30] == "pt_knight_of_christ_4" and knight.bp == PT_GUID .. index.names[30])
assert(knight.squad.bp == knight.bp and knight.hp == 0.7)
assert(index.names[15] == "pt_ordenanca_2" and not index.names[22] and not index.names[23])
local function check(list, ...)
    local expected = {...}
    assert(#list == #expected)
    for i, id in ipairs(expected) do assert(list[i] == byID[id]) end
end
check(index.combat, 6,11,12,30)
check(index.workers, 2,9)
check(index.dropoffs, 5,14,21,45)
assert(index.fortsByID[5] == byID[5] and index.fortsByID[14] == byID[14] and not index.fortsByID[21])
check(index.effects, 3,5,14,24,25)
assert(index.palmela == byID[3])
check(index.sites, 5,14,41,42,43)
check(index.auraUnits, 10,13,15,16,19)
check(index.civilian, 41,42,43,44,45,46,47,48,49,50,51,52,53,54)

function PT_CombatTick() end
function World_OwnsEntity() return false end
function Entity_GetPlayerOwner() return 1 end
function Entity_GetHealth() return 100 end
function Entity_IsUnderConstruction(e) return e.id ~= 3 end
function Entity_GetBuildingProgress() return 1 end
function Entity_GetStateModelBool() return true end
function UI_IsReplay() return true end
local watched = {}
function Rule_AddEntityEvent(_, e, _, data)
    assert(e.id == data.id)
    watched[#watched+1] = e
end
PT_EffectsTick(p, 1)
PT_EffectsTick(p, 2)
PT_PalmelaTick(p, 1)
check(watched, 3,5,14)
assert(p.palmela.castle == 3 and bpReads == #p.entities)

-- Events see live identities. The next refresh drops missing IDs and updates tiers.
byID[10].bp = PT_GUID .. "pt_archer_3"
assert(PT_Name(byID[10]) == "pt_archer_3" and index.names[10] == "pt_archer_2")
byID[15].squad = {first=byID[15]}
owned = {byID[15],byID[10]}
p.econ.freeGuard = false
PT_Refresh(p)
check(p.index.auraUnits, 10,15)
assert(p.index.names[10] == "pt_archer_3" and p.index.names[15] == "pt_ordenanca_4")
assert(not p.index.names[30] and not p.index.palmela and not next(p.index.fortsByID))
print("Portuguese snapshot order, read counts, categories, building ticks and reward tiers passed")
