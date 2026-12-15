"""Recheck Feitoria foundations between SCAR capacity updates."""
from copy import deepcopy
from native import GUID, created, ext, load, ref
from progression import AGES


def capacity():
    fort = created['ebps', 'pt_feitoria']
    table = ext(fort, 'requirement_ext').find("list[@name='requirement_table']")
    fallback, = table
    assert fallback.find("instance_reference[@name='upgrade_name']").get('value') == ref('upgrade', 'pt_cap_reached')
    donor = load('ebps', 'building_house_of_wisdom_control_abb')
    negative = ext(donor, 'requirement_ext').find("list[@name='requirement_table']")[0]
    conjunction = load('ebps', 'building_cistern_byz').find(
        ".//template_reference[@value='requirements\\required_all_in_list']")
    assert negative.get('value') == r'requirements\required_not'
    assert conjunction.get('name') == 'required'

    # The SCAR flag and foundation checks can fail together. As on the
    # Daimyo Estate, publish one usage message on the entire conjunction.
    estate = load('ebps', 'building_unit_daimyo_estate_hojo_jpn_ha_sen')
    limit = ext(estate, 'requirement_ext').find(
        "list[@name='requirement_table']/template_reference[@value='requirements\\required_all_in_list']")
    limit.set('comment', 'Feitoria build limit')
    message = fallback.find("locstring[@name='ui_name']")
    limit.find("locstring[@name='ui_name']").attrib.update(message.attrib)
    message.set('value', '0')
    message.attrib.pop('mod')
    fallback.set('name', 'requirement')
    rules = limit.find("list[@name='requirements']")
    rules[:] = [fallback]
    table[:] = [limit]

    # Every tier shares one PBG, including unfinished foundations. Each row
    # lists the alternatives that unlock one more slot at that count.
    charters = ref('upgrade', 'pt_royal_charters')
    unlocks = ((AGES[2],), (AGES[3],), (AGES[4], charters),
               (charters,), (AGES[4],), ())
    for count, alternatives in enumerate(unlocks, 1):
        rule = deepcopy(negative)
        rule.set('name', 'requirement')
        rule.set('List.ItemID', str(int(negative.get('List.ItemID')) + count - 1))
        rule.find("locstring[@name='ui_name']").set('value', '0')
        nested = rule.find("list[@name='requirement_table']")
        structure, = nested
        assert structure.get('value') == r'requirements\required_structure'
        structure.set('name', 'requirement')
        structure.find("instance_reference[@name='structure_name']").attrib.update(
            value=ref('ebps', 'pt_feitoria'), mod=GUID, overrideParent='True')
        structure.find("int[@name='required_structure_count']").attrib.update(
            value=str(count), overrideParent='True')
        assert all(flag.get('value') == 'False' for flag in structure.iter('bool'))
        both = deepcopy(conjunction)
        nested[:] = [both]
        checks = both.find("list[@name='requirements']")
        checks[:] = [structure]
        for index, upgrade in enumerate(alternatives):
            gate = deepcopy(fallback)
            gate.set('List.ItemID', str(int(fallback.get('List.ItemID')) + index))
            target = gate.find("instance_reference[@name='upgrade_name']")
            target.set('value', upgrade)
            if upgrade == charters:
                target.set('mod', GUID)
            else:
                target.attrib.pop('mod', None)
            checks.append(gate)
        rules.append(rule)
    assert len({rule.attrib['List.ItemID'] for rule in rules}) == len(rules)
