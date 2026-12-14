"""Native build-preview blockers shared by the Feitoria and Aveiro."""
from copy import deepcopy
from xml.etree import ElementTree as ET
from defenses import TIERS
from texts import loc

MIN_TILES = 8


def _rules(api):
    def source(stem):
        construction = api.ext(api.load("ebps", stem), "construction_ext")
        return construction.find("./group[@name='placement_requirements']/list[@name='requirements']")[0]

    # The cistern checks for a building owned by the player. Use the circular
    # search and exact PBG match from the Macedonian TC's deposit check.
    circle = source("building_town_center_byz_ha_mac")
    area = circle.find(".//template_reference[@name='area_option']")
    assert area.get("value").endswith(r"\circle_area_option")
    area.find("float[@name='outer_radius']").set("value", str(MIN_TILES * 4))
    match = circle.find(".//template_reference[@value='requirements\\required_is_entity_pbg']")
    match.set("name", "requirement")
    rules = [(blocker, source(donor)) for blocker, donor in (
        ("pt_capital", "building_cistern_byz"),
        ("pt_feitoria", "building_landmark_age2_cistern_byz"),
        ("pt_aveiro", "building_landmark_age2_cistern_byz_ha_mac"),
    )]
    # Reuse six native required_not identities, keeping only the cistern
    # predicate. Each tier is a separate exact PBG for placement purposes.
    donors = ("age1_academy", "age1_gatehouse", "age2_clocktower",
              "age2_palace", "age3_great_wall", "age3_spirit_way")
    for blocker, donor in zip(TIERS, donors, strict=True):
        landmark = api.load("ebps", f"building_landmark_{donor}_control_chi")
        identity = landmark.find(".//list[@name='requirements']/template_reference[@value='requirements\\required_not']")
        rule = deepcopy(rules[0][1])
        rule.set("List.ItemID", identity.attrib["List.ItemID"])
        rules.append((blocker, rule))
    assert len({rule.attrib["List.ItemID"] for _, rule in rules}) == len(rules)
    for blocker, rule in rules:
        building = ("Capital Town Center" if blocker=="pt_capital" else
                    "Aveiro Saltworks" if blocker.startswith("pt_aveiro") else "Feitoria")
        rule.find("locstring[@name='ui_name']").attrib.update(
            value=loc(f"Must be at least {MIN_TILES} tiles from your {building}."),
            mod=api.GUID, overrideParent="True")
        check = source("building_cistern_byz").find("list")[0]
        conditions = check.find(".//list[@name='requirements']")
        conditions[0] = deepcopy(match)
        conditions[0].find("instance_reference[@name='is_entity_pbg']").set("value", api.ref("ebps", blocker))
        shape = check.find("template_reference[@name='area_option']")
        check[list(check).index(shape)] = deepcopy(area)
        rule.find("list")[0] = check
        yield rule


def placement(api, root):
    rules = list(_rules(api))
    for branch in api.branches(root):
        construction = api.ext(branch, "construction_ext")
        if construction is None:
            if branch is not root:
                continue
            # The Chamber of Commerce inherits construction from its landmark
            # parent. Override only placement, preserving the native age-up.
            parent = root.find("instance_reference[@name='parent_pbg']").get("value")
            native = api.ext(api.load("ebps", parent), "construction_ext")
            construction = ET.SubElement(root.find("list[@name='extensions']"),
                                         "template_reference", native.attrib)
            construction.set("List.ParentItemID", native.get("List.ItemID"))
        group = construction.find("group[@name='placement_requirements']")
        if group is None:
            group = ET.SubElement(construction, "group", name="placement_requirements")
        checks = group.find("list[@name='requirements']")
        if checks is None:
            checks = ET.SubElement(group, "list", name="requirements")
        # Replace the empty inherited list, not the rest of the placement group
        # (terrain checks, explored-area check and construction footprint).
        checks.set("overrideParent", "True")
        checks[:] = deepcopy(rules)
        for rule in checks:
            rule.attrib.pop("List.ListAction", None)
