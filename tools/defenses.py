"""Reserve 01–08 for the TC garrison state tree, 09–11 for permanent arrows."""
from copy import deepcopy


def defenses(api, root):
    capital = api.ext(api.load("ebps", "building_town_center_capital"), "combat_ext")
    arrows = capital.find("./list[@name='hardpoints']")[0]
    actor = arrows.find(".//instance_reference[@name='ebp']").get("value")
    assert actor.endswith(r"\wpn_range_town_center_arrows")
    source = api.ext(api.load("ebps", "building_town_center"), "combat_ext")
    slots = source.find("./list[@name='hardpoints']")
    assert len(slots) == 10
    # Preserve the eight original slot identities and attachment offsets.
    # Two unused garrison slots and the capital's own default slot provide
    # exactly three independent arrows. No new list IDs or weapon actors.
    for slot in slots[8:]:
        slot.find(".//instance_reference[@name='ebp']").set("value", actor)
    slots.append(deepcopy(arrows))
    for i, slot in enumerate(slots[8:], 1):
        slot.set("comment", f"Feitoria arrow {i}")
        slot.find("bool[@name='initialize_weapons_on_creation']").set("value", "True")
    slots.set("overrideParent", "True")
    for branch in api.branches(root):
        combat = api.ext(branch, "combat_ext")
        if combat is None:
            continue
        previous = combat.find("./list[@name='hardpoints']")
        if previous is not None:
            combat.remove(previous)
        combat.insert(0, deepcopy(slots))
    assert api.ext(root, "combat_ext") is not None
