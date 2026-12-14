"""Match Portuguese landmark panels and selection shortcuts to their roles."""
from native import ET, created, deepcopy, ext, load


def _group(key, name):
    panel = ext(created['ebps', 'pt_' + key], 'ui_ext')
    group = panel.find("string[@name='selection_group']")
    if group is None:
        group = ET.SubElement(panel, 'string', name='selection_group')
    group.attrib.update(value=name, overrideParent='True')


def _shortcuts(key, donor, expected):
    # Selection-only unit types never change combat, victory or production
    # filters. Preserve all existing shortcuts when taking the donor list.
    path = "list[@name='unit_type_list_selection_keybind_only']"
    source = ext(load('ebps', donor), 'type_ext').find(path)
    assert [row.get('value') for row in source] == expected, donor
    types = ext(created['ebps', 'pt_' + key], 'type_ext')
    target = types.find(path)
    if target is None:
        target = ET.SubElement(types, 'list', name=source.get('name'))
    assert all(row.get('value') in expected for row in target), key
    target[:] = deepcopy(list(source))
    target.set('overrideParent', 'True')


def building_selection():
    # Standard buildings, including both Town Centers, retain their native
    # types. Aveiro and Feitoria share a panel without joining the TC group.
    _group('aveiro', 'pt_feitoria')
    _group('palmela', 'keep')
    _group('foundry', 'siege')
    _shortcuts('feitoria', 'building_landmark_age1_cifte_minareli_medrese_ott',
               ['economy_building'])
    _shortcuts('palmela', 'building_landmark_age3_landmarkf_mal', ['scar_keep'])
    # Guimarães already has barracks as a gameplay tag. Use the Burgrave's
    # explicit selection pair, as the Foundry does for military and siege.
    _shortcuts('guimaraes', 'building_landmark_age2_nuremberg_castle_hre',
               ['military_production_building', 'barracks'])
