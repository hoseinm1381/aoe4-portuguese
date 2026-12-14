-- Drive the live modifier lifecycle with two independent players.
function import() end
PT_GUID = "test:"
MAT_WeaponType, MUT_Addition = 1, 2
function PT_CombatTick() end
function PT_CombatCleanup() end
function PT_Has(p, name) return name == "montante" and p.researched end
function BP_GetWeaponBlueprint(name) return name end
local live, calls = {}, 0
function Modifier_Create(kind, property, usage, exclusive, amount, target)
    assert(kind == MAT_WeaponType and property == "damage_weapon_modifier")
    assert(usage == MUT_Addition and not exclusive and amount == 3)
    return target
end
function Modifier_ApplyToPlayer(target, player, duration)
    assert(duration == 0 and not live[target] and player == 1)
    live[target], calls = player, calls + 1
    return target
end
function Modifier_Remove(handle)
    assert(live[handle])
    live[handle] = nil
end
local function player(id)
    return {player=id, entities={}, effects={active={}, groups={}, buildings={}}}
end
local p, other = player(1), player(2)
PT_Match = {players={p, other}}
dofile("mod/Portuguese/assets/scar/pt/effects.scar")
PT_EffectsTick(p, 0)
assert(calls == 0)
p.researched = true
for t = 1, 10 do
    PT_EffectsTick(p, t)
    PT_EffectsTick(other, t)
end
assert(calls == 4)
for _, age in ipairs({"3", "4"}) do
    for _, suffix in ipairs({"", "_charge"}) do
        assert(live["test:pt_montante_" .. age .. suffix] == 1)
    end
end
PT_EffectsCleanup(p)
assert(next(live) == nil)
print("Portuguese Montante modifier isolation and cleanup passed")
