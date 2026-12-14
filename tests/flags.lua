dofile("mod/Portuguese/assets/scar/pt/catalog.scar")
local seen, counts = {}, {ebps=0,sbps=0}
function EBP_Exists(key) return key:sub(1,#PT_GUID)==PT_GUID end
function SBP_Exists(key) return EBP_Exists(key) end
function BP_GetEntityBlueprint(name) return {"ebps",name} end
function BP_GetSquadBlueprint(name) return {"sbps",name} end
function UI_OverrideUIProperty(bp, property, icon)
    local kind,name=bp[1],bp[2]
    assert(name:sub(1,#PT_GUID+3)==PT_GUID.."pt_")
    assert(not name:find("pt_wpn_") and not name:find("projectile"))
    assert(not seen[kind..name])
    assert(property=="flag_icon" and icon==[[images\portuguese\five_shields]])
    seen[kind..name]=true
    counts[kind]=counts[kind]+1
end
dofile("mod/Portuguese/assets/scar/pt/flags.scar")
assert(counts.sbps==65 and counts.ebps==98)
assert(seen["ebps"..PT_GUID.."pt_capital"] and seen["sbps"..PT_GUID.."pt_reward_monteiro_2"])
print("Portuguese flag scope and 163 UI overrides passed")
