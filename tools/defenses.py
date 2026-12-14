"""Reserve 01–08 for the TC garrison state tree, 09–11 for permanent arrows."""
from copy import deepcopy

FORTS = ("pt_feitoria", "pt_aveiro")
TIERS = {f"{base}_tier_{level}": (base, level)
         for base in FORTS for level in range(1, 4)}


def _set_tier(api, root, level):
    for branch in api.branches(root):
        combat = api.ext(branch, "combat_ext")
        if combat is None:
            continue
        slots = combat.find("./list[@name='hardpoints']")
        assert len(slots) == 11
        for index, slot in enumerate(slots[8:], 1):
            slot.find("bool[@name='initialize_weapons_on_creation']").set("value", str(index <= level))


def add_fort_tiers(api):
    """Copy finished buildings before catalog and PBG ID assignment."""
    for stem, (base, level) in TIERS.items():
        root = deepcopy(api.created["ebps", base])
        _set_tier(api, root, level)
        api.created["ebps", stem] = root
        api.sources["ebps", stem] = api.sources["ebps", base]


def defenses(api, root):
    capital = api.ext(api.load("ebps", "building_town_center_capital"), "combat_ext")
    arrows = capital.find("./list[@name='hardpoints']")[0]
    actor = arrows.find(".//instance_reference[@name='ebp']").get("value")
    assert actor.endswith(r"\wpn_range_town_center_arrows")
    source = api.ext(api.load("ebps", "building_town_center_jpn"), "combat_ext")
    slots = source.find("./list[@name='hardpoints']")
    assert len(slots) == 13
    # Keep the first eight garrison slots and the two dormant Daimyo arrows.
    # Use a standard capital arrow in place of the Japanese final-tier rocket.
    assert all(slot.find(".//instance_reference[@name='ebp']").get("value") == actor
               for slot in slots[10:12])
    slots[8:] = [slots[10], slots[11], deepcopy(arrows)]
    for i, slot in enumerate(slots[8:], 1):
        slot.set("comment", f"Feitoria arrow {i}")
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
    _set_tier(api, root, 0)
