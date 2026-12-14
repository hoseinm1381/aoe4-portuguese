"""Portuguese tier art, applied after set_units and before Palmela's reward copies."""
import native
from texts import loc
from units import _ext, _set


# These are attachment lists, never replacement entity blueprints. The mounted
# sets use base_horse_combined and the same left-palm shield socket. The two
# cannoneer sets share the unit_handcannon_4 animator.
LOOKS = {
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
    for age in LOOKS["ordenanca"]:
        stem = f"pt_ordenanca_{age}"
        combat = native.ext(native.created["ebps", stem], "combat_ext")
        expected = {native.ref("weapon", stem + suffix) for suffix in ("", "_brace", "_charge")}
        for wrapper in combat.findall(".//template_reference[@name='non_entity_weapon_wrapper']"):
            path = wrapper.find("instance_reference[@name='non_entity_weapon_wrapper_pbg']").get("value")
            if path not in expected:
                continue  # Keep the torch.
            assert wrapper.find("string[@name='marker_name_parent']").get("value") == "MetaRig_RArmPalmSocket"
            _set(wrapper, "animator_attachments", axe, "instance_reference")
            expected.remove(path)
        assert not expected, (stem, expected)


def monteiro():
    # Keep the javelin simulation data and swap only the projectile's art.
    # No donor damage, attack class, targeting or attack timers are imported.
    projectile = native.clone("ebps", "projectile_javelin", "pt_monteiro_dagger")
    for variant in projectile.findall("variant"):
        projectile.remove(variant)
    _set(native.ext(projectile, "entity_blueprint_ext"), "animator_attachments",
         native.resolve("attachments", "wpn_dagger_throwing_lan"), "instance_reference")
    _set(native.ext(projectile, "entity_blueprint_ext"), "animator_scale", 135)
    for age in (2, 3, 4):
        stem = f"pt_monteiro_{age}"
        combat = native.ext(native.created["ebps", stem], "combat_ext")
        for wrapper in combat.findall(".//template_reference[@name='non_entity_weapon_wrapper']"):
            path = wrapper.find("instance_reference[@name='non_entity_weapon_wrapper_pbg']").get("value")
            if not path.startswith(native.ref("weapon", stem)):
                continue
            assert wrapper.find("string[@name='marker_name_parent']").get("value") == "MetaRig_RArmPalmSocket"
            throwing = path.endswith("_throw")
            model = "wpn_dagger_held_lan" if throwing else "wpn_melee_spy_ayy"
            _set(wrapper, "animator_attachments", native.resolve("attachments", model), "instance_reference")
            bag = native.created["weapon", path.split("\\")[-1]].find("group")
            if throwing:
                _set(bag, "projectile/projectile", native.ref("ebps", "pt_monteiro_dagger"), "instance_reference")
            _set(bag, "ui_name", loc("Throwing Dagger" if throwing else "Short Sword"), "locstring")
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
                if unit == "ordenanca":
                    # Strip only the Templar back shield from the body layout.
                    assert previous[1][1] == ("MetaRig_RibCage",)
                    previous = previous[:1]
                assert previous == list(_layout(path)), (unit, age, path)
                slot.attrib.update(value=path, overrideParent="True")
