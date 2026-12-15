"""Portuguese tier art, applied after set_units and before Palmela's reward copies."""
import native
from texts import loc
from units import _ext, _set


# These are attachment lists, never replacement entity blueprints. The mounted
# sets use base_horse_combined and the same left-palm shield socket. The two
# cannoneer sets share the unit_handcannon_4 animator.
LOOKS = {
    "monteiro": {age: f"spearman_{age}_tem" for age in (2, 3, 4)},
    "ordenanca": {
        1: "tier1_spearman_sco",
        2: "tier2_spearman_sco",
        3: "earlsguard_3_lan",
        4: "earlsguard_4_lan",
    },
    "knight_of_christ": {
        3: "knight_templar_3_tem",
        4: "tier1_templar_master_cru",  # French campaign Grand Master, age IV
    },
    "frontier_rider": {
        2: "tier2_cavalry_horseman_nrm",  # Light horse and striped kite shield
        # Keep the Genitour sets at III and IV.
    },
    "espingardeiro": {4: "tier4_handcannon_hre"},
}


def _layout(path):
    art = native.load("attachments", path)
    parts = art.findall('group//template_reference[@name="attachments"]')
    assert parts, path
    for part in parts:
        markers = part.findall('.//string[@name="marker_name_parent"]')
        yield part.get("value"), tuple(m.get("value") for m in markers)


def ordenanca():
    # The Scots' long-handled axe uses the same right palm socket. Retain the
    # heavy spearman rig and all three simulation wrappers, including brace.
    axe = native.resolve("attachments", "wpn_melee_manatarms_lochaber_axe_sco")
    # Use the same localized name as the native axe on all three attacks.
    donor = native.load("weapon", "weapon_manatarms_2_lochaber_axe_sco")
    axe_name = donor.find("group/locstring[@name='ui_name']").get("value")
    for age in LOOKS["ordenanca"]:
        stem = f"pt_ordenanca_{age}"
        combat = native.ext(native.created["ebps", stem], "combat_ext")
        expected = set()
        for suffix in ("", "_brace", "_charge"):
            bag = native.created["weapon", stem + suffix].find("group")
            _set(bag, "ui_name", axe_name, "locstring")
            expected.add(native.ref("weapon", stem + suffix))
        for wrapper in combat.findall(".//template_reference[@name='non_entity_weapon_wrapper']"):
            path = wrapper.find("instance_reference[@name='non_entity_weapon_wrapper_pbg']").get("value")
            if path not in expected:
                continue  # Keep the torch.
            assert wrapper.find("string[@name='marker_name_parent']").get("value") == "MetaRig_RArmPalmSocket"
            _set(wrapper, "animator_attachments", axe, "instance_reference")
            expected.remove(path)
        assert not expected, (stem, expected)


def monteiro():
    # Mansa's projectile has its own detonation action. Take only the art
    # and keep the Donso projectile's simulation, including its impact tree.
    projectile = "pt_monteiro_javelin_projectile"
    flight = native.clone("ebps", "projectile_javelin", projectile)
    mansa = native.load("ebps", "projectile_javelin_poison")
    art = native.ext(mansa, "entity_blueprint_ext").find("instance_reference[@name='animator_attachments']")
    native.ext(flight, "entity_blueprint_ext").find("instance_reference[@name='animator_attachments']").set(
        "value", art.get("value"))
    for age in (2, 3, 4):
        stem = f"pt_monteiro_{age}"
        # Keep the throwing rig and its Mansa javelin. Only the regular
        # and charge slots borrow the Sengoku club mesh for this tier.
        club = native.resolve("attachments", f"wpn_melee_kanabo_{age}_2handmace_jpn_ha_sen")
        donor = native.load("ebps", f"unit_mansa_javelin_{age}_mal")
        wrapper_path = ".//template_reference[@name='non_entity_weapon_wrapper']"
        donor_hand, = native.ext(donor, "combat_ext").findall(wrapper_path)
        palm = "string[@name='marker_name_parent']"
        assert donor_hand.find(palm).get("value") == "MetaRig_RArmPalmSocket"
        javelin = donor_hand.find("instance_reference[@name='animator_attachments']").get("value")
        combat = native.ext(native.created["ebps", stem], "combat_ext")
        wrappers = {w.find("instance_reference[@name='non_entity_weapon_wrapper_pbg']").get("value"): w
                    for w in combat.findall(wrapper_path)}
        for suffix, label, art_path in (("", "Two-Handed Club", club),
                                        ("_charge", "Two-Handed Club", club),
                                        ("_throw", "Javelin", javelin)):
            hand = wrappers[native.ref("weapon", stem + suffix)]
            assert hand.find(palm).get("value") == "MetaRig_RArmPalmSocket"
            _set(hand, "animator_attachments", art_path, "instance_reference")
            bag = native.created["weapon", stem + suffix].find("group")
            if suffix == "_throw":
                _set(bag, "projectile/projectile", native.ref("ebps", projectile), "instance_reference")
            _set(bag, "ui_name", loc(label), "locstring")
            bag.find("locstring[@name='ui_name']").set("mod", native.GUID)


def feitoria(root):
    """Borrow the Han trade courtyard visuals, keeping TC-sized Portuguese gameplay."""
    donor = native.load("ebps", "building_landmark_age1_han_caravanserai_ott")
    parent = native.load("ebps", donor.find("instance_reference[@name='parent_pbg']").get("value"))
    tc = native.load("ebps", "building_town_center")
    box = native.ext(tc, "site_ext").find("group[@name='footprint_scale']")
    art = native.ext(parent, "entity_blueprint_ext")
    actor = _ext(native, root, "entity_blueprint")
    for key in ("animator_attachments", "animator_scale"):
        source = art.find(f"*[@name='{key}']")
        _set(actor, key, source.get("value"), source.tag)
    site = _ext(native, root, "site")
    site.append(native.deepcopy(box))
    stamp = native.ext(donor, "building_presentation_ext").find("file[@name='construction_stamp']")
    _set(_ext(native, root, "building_presentation"), "construction_stamp", stamp.get("value"), "file")
    # Replace the TC mesh, bell and outskirts together. No landmark logic.
    groups = native.ext(root, "tier_ext").find("list[@name='tier_group_list']")
    groups[:] = native.deepcopy(list(native.ext(donor, "tier_ext").find("list[@name='tier_group_list']")))
    groups.set("overrideParent", "True")
    # This rig has no TC firing sockets. Keep the existing fallback offsets.
    for row in native.ext(root, "combat_ext").findall(".//list[@name='firing_offset_markers']"):
        row[:] = []
        row.set("overrideParent", "True")


def appearance():
    ordenanca()
    monteiro()
    for unit, looks in LOOKS.items():
        for age, name in looks.items():
            path = native.resolve("attachments", name)
            # A freshly trained unit and every earlier tier upgrading into it
            # must resolve to the same art. Keep the upgrade actions intact.
            for start in range(1, age + 1):
                entity = native.created.get(("ebps", f"pt_{unit}_{start}"))
                if entity is None:
                    continue
                tier = native.ext(entity, "tier_ext")
                rows = tier.find('.//list[@name="tier_group"]')
                slot = rows[age - start].find('instance_reference[@name="attachments"]')
                previous = list(_layout(slot.get("value")))
                if unit == "monteiro":
                    # The Templar light spearman supplies only a body mesh.
                    # Drop the Donso shield without changing the throw animator.
                    assert len(previous) == 2 and previous[1][1] == ("MetaRig_LArmPalmSocket",)
                    previous = previous[:1]
                if unit == "ordenanca":
                    # Strip only the Templar back shield from the body layout.
                    assert previous[1][1] == ("MetaRig_RibCage",)
                    previous = previous[:1]
                assert previous == list(_layout(path)), (unit, age, path)
                slot.attrib.update(value=path, overrideParent="True")
