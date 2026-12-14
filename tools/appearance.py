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
    """Scale the single-player trading courtyard and the placement grid together."""
    donor = native.load("ebps", "building_rogue_vassal_settlement")
    box = native.ext(donor, "site_ext").find("group[@name='footprint_scale']")
    half = 5 * 2  # Five tiles at four world units per tile.
    assert [float(i.get("value")) for i in box] == [8, 8]
    actor = _ext(native, root, "entity_blueprint")
    _set(actor, "animator_attachments", native.resolve("attachments", "building_unit_infantry"), "instance_reference")
    _set(actor, "animator_scale", int(100 * half / float(box[0].get("value"))))
    site = _ext(native, root, "site")
    for axis in ("x", "y"):
        _set(site, "footprint_scale/" + axis, half)
    stamp = native.ext(native.load("ebps", "building_defense_keep"), "building_presentation_ext").find("file[@name='construction_stamp']")
    _set(_ext(native, root, "building_presentation"), "construction_stamp", stamp.get("value"), "file")
    # Keep one local row. The settlement's partial tier list inherits Byzantine
    # list IDs that are not valid under the TC. Copy only its art and animation.
    groups = native.ext(root, "tier_ext").find("list[@name='tier_group_list']")
    del groups[1:]
    del groups[0][1:]
    visual = native.ext(donor, "tier_ext").find(".//group[@name='tier']")
    for key in ("attachments", "tier_attachment_action"):
        node = visual.find(f"*[@name='{key}']")
        _set(groups[0][0], key, node.get("value"), node.tag)
    # This rig has no TC firing sockets. Keep the existing fallback offsets.
    for row in native.ext(root, "combat_ext").findall(".//list[@name='firing_offset_markers']"):
        row[:] = []
        row.set("overrideParent", "True")


def appearance():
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
                    # Strip only the Templar back shield. The spear and brace use
                    # the original hand sockets on the shared infantry skeleton.
                    assert previous[1][1] == ("MetaRig_RibCage",)
                    previous = previous[:1]
                assert previous == list(_layout(path)), (unit, age, path)
                slot.attrib.update(value=path, overrideParent="True")
