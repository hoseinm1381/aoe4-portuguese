-- Independent per-receiver state. Repeated grants or removal of a static
-- ability indicate that the card lifetime diverged from its modifier.
function BP_GetAbilityBlueprint(name) return name end
function Squad_HasAbility(s, bp) return s[bp] == true end
function Squad_AddAbility(s, bp)
    assert(bp:find("pt:pt_info_", 1, true) == 1 and not s[bp])
    s[bp] = true
end
function Squad_RemoveAbility(s, bp)
    assert(s[bp])
    s[bp] = nil
end
Entity_HasAbility, Entity_AddAbility, Entity_RemoveAbility = Squad_HasAbility, Squad_AddAbility, Squad_RemoveAbility
dofile("mod/Portuguese/assets/scar/pt/status.scar")
