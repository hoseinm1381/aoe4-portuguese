"""Activate permanent arrows on the existing building, without converting its EBP."""
from copy import deepcopy

FORTS = ("pt_feitoria", "pt_aveiro")


def fort_upgrades(api):
    # Like the Japanese TC, complete a local upgrade per unlocked slot.
    # Its own tier trees include Daimyo effects and the third actor is a rocket.
    # The land Arrowslits action adds 4 m to every arrow when slot 0
    # unlocks. Its naval counterpart enables that same slot without the bonus.
    actions = ("naval_arrowslits", "outpost_springald", "outpost_cannon")
    for level, name in enumerate(actions, 1):
        donor = api.load("upgrade", "upgrade_" + name)
        path = "./group/group[@name='state_tree_references']/template_reference[@name='on_action_tree']/state_tree_node"
        branch = donor.find(path).get("value")
        assert branch == "upgrade_outpost\\upgrade_" + name
        source = ("upgrade", "pt_ordenanca_ready")
        key = ("upgrade", "pt_fort_arrow_" + str(level))
        root = deepcopy(api.created[source])
        root.find(path).set("value", branch)
        for name, value in (("ui_event_cue", "False"), ("hotkey_binding", ""), ("hotkey_name", "")):
            root.find(f".//*[@name='{name}']").attrib.update(value=value, overrideParent="True")
        api.created[key] = root
        api.sources[key] = api.sources[source]


def fort_ranges(api):
    from units import _clone, _set
    # Only the two forts use this mount. The garrison already has a native
    # 24 m weapon, so keep its original tuning and leave Town Centers alone.
    mount = _clone(api, "ebps", "wpn_range_town_center_arrows", "pt_wpn_range_town_center_arrows")
    weapon = api.ext(mount, "weapon_ext").find("instance_reference[@name='weapon']")
    assert weapon.get("value") == api.resolve("weapon", "weapon_town_center_arrows")
    shot = _clone(api, "weapon", weapon.get("value"), "pt_fort_arrow")
    _set(shot.find("group"), "range/max", 7 * 4)
    weapon.attrib.update(value=api.ref("weapon", "pt_fort_arrow"), overrideParent="True")


def defenses(api, root):
    def slots(blueprint):
        return api.ext(blueprint, "combat_ext").find("list[@name='hardpoints']")

    keep = api.load("ebps", "building_defense_keep")
    layout = slots(keep)
    tc = slots(api.load("ebps", "building_town_center_jpn"))
    arrow = tc[10]
    assert arrow.find(".//instance_reference[@name='ebp']").get("value").endswith(r"\wpn_range_town_center_arrows")
    assert not layout[4].find(".//instance_reference[@name='ebp']").get("value")
    # The Keep's native garrison dispatcher starts at slot 8. Preserve that
    # offset with its own blank slot template and retain the TC's 8 occupants.
    rows = [deepcopy(arrow) for _ in range(3)] + [deepcopy(layout[4]) for _ in range(4)] + list(tc[:8])
    for i, row in enumerate(rows):
        row.attrib.clear()
        row.attrib.update(name="hardpoint", **{"List.ItemID": layout[i].get("List.ItemID")})
        row.find("bool[@name='initialize_weapons_on_creation']").set("value", "False")
    layout[:] = rows
    layout.set("overrideParent", "True")
    for branch in api.branches(root):
        combat = api.ext(branch, "combat_ext")
        if combat is None:
            continue
        previous = slots(branch)
        if previous is not None:
            combat.remove(previous)
        combat.insert(0, deepcopy(layout))
    hold = api.ext(root, "hold_ext")
    for key in ("on_loaded_squad_action_tree", "on_unloaded_squad_instant_action_tree"):
        path = f"template_reference[@name='{key}']/state_tree_node"
        hold.find(path).attrib.update(value=api.ext(keep, "hold_ext").find(path).get("value"), overrideParent="True")
