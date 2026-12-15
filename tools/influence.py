"""Feitoria placement preview and native tooltip rows. SCAR applies the bonus."""
from defenses import FORTS

RECIPIENTS = (
    "pt_capital", "pt_town_center", "pt_dock", "pt_house", "pt_mill", "pt_farm",
    "pt_lumber_camp", "pt_mining_camp", "pt_market", "pt_monastery", "pt_university",
    "pt_alcobaca", "pt_sintra", "pt_batalha",
)


def building_tooltips(api):
    from texts import loc

    # These French landmarks format their own descriptions in preference
    # to help_text. Other buildings (notably walls) need their formatters.
    for key in ('pt_guimaraes', 'pt_foundry'):
        panel = api.ext(api.created['ebps', key], 'ui_ext')
        panel.remove(panel.find("template_reference[@name='help_text_formatter']"))

    # Keep the explicit empty list so no French discount can be inherited.
    for key in ('pt_keep', 'pt_range', 'pt_stable', 'pt_guimaraes'):
        panel = api.ext(api.created['ebps', key], 'ui_ext')
        rows = panel.find("list[@name='ui_extra_infos']")
        assert len(rows) == 1 and rows[0].find("file[@name='icon']").get('value') in (
            'influence_buff', 'influence_decorator'), key
        rows[:] = []
        rows.set('overrideParent', 'True')

    # Use the static recipient row, with the same list override as the HRE
    # House. Do not copy its Emergency Repairs formatter or add an ability.
    donor = api.ext(api.load('ebps', 'building_unit_bbworkshop_fre'), 'ui_ext')
    row, = donor.find("list[@name='ui_extra_infos']")
    row.attrib.pop('List.ListAction', None)
    assert row.find("file[@name='icon']").get('value') == 'influence_decorator'
    assert row.find("template_reference[@name='description_formatter']").get('value') == ''
    row.find("locstring[@name='description']").attrib.update(
        mod=api.GUID, overrideParent='True',
        value=loc('Gains +40% maximum Health within 2 tiles of a Feitoria or Aveiro Saltworks.'))
    for key in RECIPIENTS:
        root = api.created['ebps', key]
        panel = api.ext(root, 'ui_ext')
        if panel is None:
            parent = root.find("instance_reference[@name='parent_pbg']").get('value')
            inherited = next(api.ext(b, 'ui_ext') for b in api.lineage('ebps', parent)
                             if api.ext(b, 'ui_ext') is not None)
            # Only override this list. Names, help, icons and selection
            # templates continue to come from the normal building parent.
            panel = api.ET.SubElement(root.find("list[@name='extensions']"),
                                      'template_reference', dict(inherited.attrib))
            panel.set('List.ParentItemID', inherited.get('List.ItemID'))
        rows = panel.find("list[@name='ui_extra_infos']")
        if rows is None:
            rows = api.ET.SubElement(panel, 'list', name='ui_extra_infos')
        assert len(rows) == 0, key
        rows.set('overrideParent', 'True')
        rows.append(api.deepcopy(row))


def influence(api):
    from buildings import transplant

    # The Golden Horde pair shares palette 1. Neither generator needs a
    # requirement, a district bonus tree or a reference to another building.
    for names, donor, radius in (
        (FORTS, "building_fortified_outpost_mon_ha_gol", 8),
        (RECIPIENTS, "building_resource_pasture_mon_ha_gol", 0),
    ):
        source = api.ext(api.load("ebps", donor), "district_generator_ext")
        for name in names:
            root = api.created["ebps", name]
            generator = transplant(root, source)
            settings = {v.get("name"): v.get("value") for v in generator}
            assert settings["range_metres"] == str(radius), name
            assert settings["is_root_generator"] == str(radius > 0), name
            assert settings["district_palette_id"] == "1", name
            assert settings["generator_value"] == "0", name
            assert settings["disable_generation_on_spawn"] == "False", name
            assert len(generator.find("list[@name='requirements']")) == 0, name
            assert api.ext(root, "district_bonuses_ext") is None, name
