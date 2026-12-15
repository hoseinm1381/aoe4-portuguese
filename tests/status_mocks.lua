-- The static card is displayed only when its own entity has the local marker.
function BP_GetAbilityBlueprint(name) return name end
function BP_GetUpgradeBlueprint(name) return name end
function Entity_HasUpgrade(e, key) return e[key] == true end
function Entity_CompleteUpgrade(e, key)
    assert(e.id and not e[key])
    e[key] = true
end
function Entity_RemoveUpgrade(e, key)
    assert(e.id and e[key])
    e[key] = nil
end
dofile("mod/Portuguese/assets/scar/pt/status.scar")
