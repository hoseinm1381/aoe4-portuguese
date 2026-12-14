"""Generate the Portuguese combat roster from the installed official XML.

Values in ROSTER are in design-document tiles and seconds. Weapon range
and default movement use four world units per tile. Clones stay sparse.
The owning project supplies local identities, UI and age/tier progression.
"""
from copy import deepcopy
import xml.etree.ElementTree as ET

# donor stem, (food, wood, gold, seconds), speed, first age,
# (HP, melee armor, ranged armor, damage, special value) per age.
ROSTER = {
    "ordenanca": ("unit_heavy_spearman_{}_tem", (0, 0, 0, 15), 1.25, 1,
                  [(85, 2, 2, 8, 2), (110, 3, 3, 11, 3), (140, 4, 4, 14, 4), (170, 5, 5, 17, 5)]),
    "frontier_rider": ("unit_genitour_{}_tem", (50, 50, 0, 20), 1.56, 2,
                       [(70, 0, 2, 5, 5), (85, 0, 3, 7, 7), (100, 0, 4, 9, 9)]),
    "monteiro": ("unit_spearman_{}_mal", (30, 0, 60, 18), 1.375, 2,
                 [(110, 0, 0, 10, 15), (130, 0, 0, 13, 18), (160, 0, 0, 16, 21)]),
    "knight_of_christ": ("unit_knight_{}_hre", (80, 0, 110, 30), 1.69, 3,
                         [(180, 4, 4, 20, 30), (220, 5, 5, 25, 35)]),
    "espingardeiro": ("unit_handcannon_4_fre", (90, 0, 110, 32), 1.25, 3,
                      [(90, 0, 0, 23, None), (120, 0, 0, 32, None)]),
    "organ_gun": ("unit_ribauldequin_4_fre", (0, 250, 250, 40), None, 3,
                  [(140, 12, 0, 18, 4), (175, 16, 0, 24, 3.75)]),
    "war_nau": ("unit_naval_combat_warship_4_hre", (120, 220, 160, 45), 1.65, 3,
                [(550, 0, 6, 24, 10)]),
}


def _clone(api, kind, donor, target):
    root = api.clone(kind, donor, target)
    for variant in root.findall("variant"):
        root.remove(variant)
    return root


def _path(root, path, tag="group"):
    parts = path.split("/")
    for index, part in enumerate(parts):
        child = root.find(f"*[@name='{part}']")
        if child is None:
            child = ET.SubElement(root, tag if index == len(parts) - 1 else "group", name=part)
        root = child
    return root


def _set(root, path, value, tag="float"):
    node = _path(root, path, tag)
    assert node.tag == tag, (path, node.attrib)
    node.attrib.update(value=str(value), overrideParent="True")


def _pair(root, path, value):
    for name in ("min", "max"):
        _set(root, path + "/" + name, value)


def _ext(api, root, name):
    """Find the live extension or recover its list identity from the parent."""
    category = root.get("template")
    prefix = "ebpextensions" if category == "ebps" else "sbpextensions"
    source = root
    while True:
        ext = source.find(f"list/template_reference[@value='{prefix}\\{name}_ext']")
        if ext is not None:
            if source is root:
                return ext
            item = ext.attrib["List.ItemID"]
            return ET.SubElement(root.find("list"), ext.tag, {
                "name": ext.attrib["name"], "value": ext.attrib["value"],
                "List.ItemID": item, "List.ParentItemID": item,
            })
        parent = source.find("*[@name='parent_pbg']")
        if parent is None or not parent.get("value"):
            raise ValueError(f"Missing {name}_ext for {category}")
        source = api.load(category, parent.get("value"))


def _stats(api, root, cost, speed, stats):
    health = _ext(api, root, "health")
    hp, melee, ranged, _, _ = stats
    _set(health, "hitpoints", hp)
    armor = _path(health, "armor_scaler_by_damage_type", "enum_table")
    _set(armor, "Melee", melee)
    _set(armor, "Ranged", ranged)
    time = _path(_ext(api, root, "cost"), "time_cost")
    resources = _path(time, "cost", "enum_table")
    for resource, value in zip(("food", "wood", "gold"), cost):
        _set(resources, resource, value)
    _set(time, "time_seconds", cost[-1])
    if speed is not None:
        scaling = _path(_ext(api, root, "moving"), "speed_scaling_table", "enum_table")
        _set(scaling, "default_speed", 4 * speed)


def _reset_list(root, name):
    table = _path(root, name, "list")
    table.clear()
    table.attrib.update(name=name, overrideParent="True")
    return table


def _bonuses(api, bag, **values):
    # Only these targets get bonus damage. Explicitly drop inherited elephant
    # and spearman multipliers from the donor's main and charge attacks.
    table = _reset_list(bag, "target_type_table")
    for target, bonus in values.items():
        if target == "cavalry":
            donor = "weapon_spearman_1"
        elif target == "ranged":
            donor = "weapon_genitour_3_tem"
        else:
            donor = "weapon_naval_combat_ship_springald"
        example = api.load("weapon", donor).find("group/list[@name='target_type_table']")
        row = deepcopy(example[1 if target == "building" else 0])
        row.attrib.pop("List.ListAction", None)
        _set(row, "unit_type", target, "enum")
        _set(row, "base_damage_modifier", bonus)
        table.append(row)


# The game adds a simulation tick to each regular attack cycle. Subtract
# it from recovery only, once per attack (never per projectile in a burst).
def _recovery(bag, kind, seconds):
    _pair(bag, kind + "/duration", seconds - 0.125)


def _naval(api, ebp, stem, damage, bonus):
    # The core warship has three mounts per side. The first mount on each
    # side drives auto-targeting. Keep those two separate from their followers.
    for suffix in ("", "_ai"):
        weapon = _clone(api, "weapon", "weapon_naval_warship_cannon" + suffix + "_western", stem + suffix)
        bag = _path(weapon, "weapon_bag")
        _pair(bag, "damage", damage)
        _recovery(bag, "reload", 3.75)
        _set(bag, "range/max", 8.5 * 4)
        _bonuses(api, bag, ship=bonus, building=bonus)
        for side in ("left", "right"):
            mount = _clone(api, "ebps", "wpn_range_naval_waship_cannon_" + side + suffix,
                           "pt_nau_cannon_" + side + suffix)
            _set(_ext(api, mount, "weapon"), "weapon", api.ref("weapon", stem + suffix), "instance_reference")

    base = api.load("ebps", "unit_naval_combat_warship_4")
    points = _reset_list(_ext(api, ebp, "combat"), "hardpoints")
    original = _ext(api, base, "combat").find("list[@name='hardpoints']")
    assert len(original) == 6
    for n, source in enumerate(original):
        hp = deepcopy(source)
        table = hp.find("list[@name='weapon_table']")
        # No chain-shot mode. Retain the original port/starboard sockets.
        del table[1:]
        side = "left" if n < 3 else "right"
        suffix = "_ai" if n % 3 == 0 else ""
        slot = table.find(".//instance_reference[@name='ebp']")
        slot.set("value", api.ref("ebps", "pt_nau_cannon_" + side + suffix))
        points.append(hp)


def _weapons(api, ebp, stem, slug, damage, special):
    if slug == "war_nau":
        _naval(api, ebp, stem, damage, special)
        return
    combat = _ext(api, ebp, "combat")
    if slug == "monteiro":
        # The squad passive and the equipment entry are independent. Drop
        # the latter too, retaining the Donso throw and its native recharge.
        table, = combat.findall(".//list[@name='weapon_table']")
        assert table.get("overrideParent") == "True"
        brace, = [entry for entry in table if any("spearwall" in n.get("value", "")
                  for n in entry.iter("instance_reference"))]
        table.remove(brace)
    generated = set()
    for slot in combat.findall(".//instance_reference[@name='non_entity_weapon_wrapper_pbg']"):
        donor = slot.get("value").split("\\")[-1]
        if "torch" in donor:
            continue
        suffix = ""
        if "charge" in donor:
            suffix = "_charge"
        elif "spearwall" in donor or "brace" in donor:
            suffix = "_brace"
        elif "donso" in donor:
            suffix = "_throw"
        elif "building_fire" in donor:
            suffix = "_building"
        elif "incen" in donor:
            suffix = "_incendiary"
        name = stem + suffix
        assert suffix not in generated, (name, donor)
        generated.add(suffix)
        weapon = _clone(api, "weapon", donor, name)
        bag = _path(weapon, "weapon_bag")
        slot.attrib.update(value=api.ref("weapon", name), overrideParent="True")
        if suffix == "_throw":
            _pair(bag, "damage", damage)
            _bonuses(api, bag, cavalry=special)
            continue
        if suffix != "_building":
            _pair(bag, "damage", special if suffix == "_charge" and slug == "knight_of_christ" else damage)

        if slug in ("ordenanca", "monteiro"):
            _bonuses(api, bag, **({"cavalry": special} if slug == "ordenanca" and suffix == "_brace" else {}))
            if slug == "ordenanca":
                _reset_list(_path(bag, "damage"), "on_penetrated_state_trees")
            if not suffix:
                # 0.25s wind-up + 0.75s wind-down + cooldown.
                _recovery(bag, "cooldown", .875 if slug == "ordenanca" else .375)
        elif slug == "frontier_rider":
            if suffix != "_building":
                _bonuses(api, bag, ranged=special)
            _set(bag, "range/max", 4.5 * 4)
            # Fire aim is already zero. Keep the Genitour clip's 0.625s
            # impact marker and move 0.25s of wind-up to recovery.
            _set(bag, "fire/wind_up", 0.375)
            _recovery(bag, "reload", 1.25)  # 1.625s including the tick
        elif slug == "knight_of_christ" and not suffix:
            _recovery(bag, "cooldown", 1.125)  # + 0.5s wind-up
        elif slug == "espingardeiro":
            _set(bag, "range/max", 4.5 * 4)
            _recovery(bag, "reload", 1.5)  # + 0.25s aim + 0.5s wind-down
        elif slug == "organ_gun":
            _set(bag, "range/max", 4.25 * 4)
            _pair(bag, "burst/duration", 1)
            _pair(bag, "burst/rate_of_fire", 6)
            _recovery(bag, "reload", special)
    assert "" in generated, stem
    if slug == "monteiro":
        assert "_throw" in generated


def _squad(api, squad, stem, slug):
    loadout = _ext(api, squad, "squad_loadout")
    entity, = loadout.findall(".//instance_reference[@name='type']")
    entity.attrib.update(value=api.ref("ebps", stem), overrideParent="True")
    if slug == "war_nau":
        base = api.load("sbps", "unit_naval_combat_warship_4")
        source = _ext(api, base, "squad_ability").find("list[@name='abilities']")
        table = _reset_list(_ext(api, squad, "squad_ability"), "abilities")
        table.extend(deepcopy(list(source)))
    if slug in ("war_nau", "monteiro", "knight_of_christ"):
        table = _ext(api, squad, "squad_ability").find("list[@name='abilities']")
        for ability in list(table):
            if ability.get("value", "").endswith(("\\naval_chain_shot", "\\spearman_spearwall", "\\inspired_infantry_hre")):
                table.remove(ability)


def generate(api):
    for slug, (pattern, cost, speed, first, ages) in ROSTER.items():
        for age, stats in enumerate(ages, first):
            donor = pattern.format(max(age, 3) if slug in ("ordenanca", "frontier_rider") else age)
            stem = f"pt_{slug}_{age}"
            ebp = _clone(api, "ebps", donor, stem)
            sbp = _clone(api, "sbps", donor, stem)
            if slug == "monteiro":
                # Keep the spearshield animator that owns the throw cooldown.
                # Only the visible body and shield use the Serjeant's age set.
                model = api.load("ebps", f"unit_serjeant_tem_{age}")
                look = _ext(api, model, "tier").find(".//instance_reference[@name='attachments']")
                tier = _ext(api, ebp, "tier").find(".//instance_reference[@name='attachments']")
                tier.attrib.update(value=look.get("value"), overrideParent="True")
            _stats(api, ebp, cost, speed, stats)
            _weapons(api, ebp, stem, slug, *stats[3:])
            _squad(api, sbp, stem, slug)
            if slug == "ordenanca":
                for node in ebp.iter():
                    value = node.get("value", "")
                    if value.endswith("\\wpn_siege_torch_eng"):
                        node.set("value", r"attachments\attachment_lists\races\french\weapons\wpn_siege_torch_fre")
                    elif "\\spearman\\audio\\eng\\" in value:
                        node.set("value", value.replace("\\eng\\", "\\fre\\"))


def montante(api):
    """Create combat-only replacements after the normal MAA tier/UI pass.

    The owning squad, its upgrades and its training command remain unchanged.
    The standard combat simulation handles all cleave hits and kill credit.
    """
    greatsword = api.load("ebps", "unit_landsknecht_3_hre")
    wrappers = _ext(api, greatsword, "combat").findall(
        ".//template_reference[@name='non_entity_weapon_wrapper']")
    visuals = {w.find("instance_reference[@name='non_entity_weapon_wrapper_pbg']").get("value").split("\\")[-1]:
               w.find("instance_reference[@name='animator_attachments']").get("value") for w in wrappers}
    for age in (3, 4):
        base = f"pt_manatarms_{age}"
        stem = f"pt_montante_{age}"
        source = api.created["ebps", base]
        unit = _clone(api, "ebps", api.sources["ebps", base], stem)
        unit[:] = [deepcopy(n) for n in source if n.tag != "variant"]
        slots = _ext(api, unit, "combat").findall(".//template_reference[@name='non_entity_weapon_wrapper']")
        base_weapon = f"weapon_manatarms_{age}"
        damage = api.load("weapon", base_weapon).find("group/group[@name='damage']/float[@name='max']")
        for suffix in ("", "_charge"):
            donor = base_weapon + suffix
            target = stem + suffix
            weapon = _clone(api, "weapon", donor, target)
            bag = _path(weapon, "weapon_bag")
            _pair(bag, "damage", int(damage.get("value")) + 3)
            sword = f"weapon_landsknecht_3{suffix}_hre"
            native = api.load("weapon", sword).find("group[@name='weapon_bag']")
            arc = deepcopy(native.find("group[@name='area_effect']"))
            for field in arc.iter("float"):
                if field.get("name") in ("outer_radius", "near", "mid", "far") and (
                        field.get("name") == "outer_radius" or field in list(arc.find("group[@name='distance']"))):
                    field.attrib.update(value=str(float(field.get("value")) / 2), overrideParent="True")
            for item in (arc, deepcopy(native.find("enum[@name='weapon_class']"))):
                old = bag.find(f"*[@name='{item.get('name')}']")
                if old is not None:
                    bag.remove(old)
                bag.append(item)
            wrapper, = [w for w in slots if w.find("instance_reference[@name='non_entity_weapon_wrapper_pbg']")
                        .get("value").endswith("\\" + donor)]
            _set(wrapper, "non_entity_weapon_wrapper_pbg", api.ref("weapon", target), "instance_reference")
            _set(wrapper, "animator_attachments", visuals[sword], "instance_reference")
