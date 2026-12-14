"""Portuguese tier art, applied after set_units and before Palmela's reward copies."""
import native


# These are attachment lists, never replacement entity blueprints. The mounted
# sets use base_horse_combined and the same left-palm shield socket. The two
# cannoneer sets share the unit_handcannon_4 animator.
LOOKS = {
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


def appearance():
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
                assert list(_layout(slot.get("value"))) == list(_layout(path)), (unit, age, path)
                slot.attrib.update(value=path, overrideParent="True")
