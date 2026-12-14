"""Native Palmela Castle commands for choosing the next Reconquista reward."""
from buildings import building, transplant
from native import created, deepcopy, ext, lineage, load, ref, sources
from progression import bind_grid, field, position
from texts import U, ui
from units import ROSTER, _set


# Row three leaves the Keep upgrades on Q and W.
CHOICES = (
    ('frontier_rider', 'tech_phalanx'),
    ('monteiro', 'tech_armor_clad'),
    ('ordenanca', 'tech_steel_barding'),
    ('knight_of_christ', 'tech_repeater_damage'),
    ('espingardeiro', 'tech_upgrade_greased_axles_improved_mon'),
)


def _reward_queue(castle):
    # The House of Wisdom registers free units as hidden spawn items. Its
    # empty display-only NOT hides the button without blocking a SCAR order.
    donor = load('ebps', 'building_house_of_wisdom_control_abb_ha_01')
    pool = ext(donor, 'spawner_ext').find("list[@name='spawn_items']")
    free = 'unit_economic_2_free_abb_ha_01'
    item = next(x for x in pool if x.find("*[@name='squad']") is not None
                and x.find("*[@name='squad']").get('value').endswith(free))
    hidden = ext(load('sbps', free), 'squad_requirement_ext').find('list')[0]
    assert hidden.get('value') == r'requirements\required_not'
    assert hidden.find('enum').get('value') == 'display' and not len(hidden.find('list'))
    assert ext(castle, 'spawner_ext') is None
    producer = transplant(castle, ext(load('ebps', 'building_defense_keep'), 'spawner_ext'))
    table = producer.find("list[@name='spawn_items']")
    table.set('overrideParent', 'True')
    assert len(table) == 0
    for unit, _ in CHOICES:
        first, tiers = ROSTER[unit][3:]
        for tier in range(first, first + len(tiers)):
            base = f'pt_{unit}_{tier}'
            reward = f'pt_reward_{unit}_{tier}'
            # Native time and price belong to the loadout entity. Leave its
            # population and all stats intact, including ordinary tier targets.
            for cat in ('ebps', 'sbps'):
                assert (cat, reward) not in created
                sources[cat, reward] = sources[cat, base]
                created[cat, reward] = deepcopy(created[cat, base])
            cost = ext(created['ebps', reward], 'cost_ext').find("group[@name='time_cost']")
            for resource in ('food', 'wood', 'gold', 'stone'):
                _set(cost.find("enum_table[@name='cost']"), resource, 0)
            field(cost, 'time_seconds', 3)
            assert cost.find("float[@name='time_seconds']").get('value') == '3'
            squad = created['sbps', reward]
            entity, = ext(squad, 'squad_loadout_ext').findall(".//instance_reference[@name='type']")
            assert entity.get('value') == ref('ebps', base)
            entity.set('value', ref('ebps', reward))
            ext(squad, 'squad_requirement_ext').find('list')[:] = [deepcopy(hidden)]
            field(ext(squad, 'squad_ui_ext'), 'hotkey_name', '')

            entry = deepcopy(item)
            entry.set('List.ItemID', pool[len(table)].get('List.ItemID'))
            entry.set('comment', reward)
            entry.find("list[@name='additional_squads']")[:] = []
            field(entry, 'squad', ref('sbps', reward))
            field(entry, 'hotkey_binding', '')
            field(entry, 'can_be_cancelled', 'False')
            table.append(entry)
    assert len({x.get('List.ItemID') for x in table}) == 14
    # Aveiro shares only the free guard entries. Its paid commands stay intact.
    aveiro = ext(building('aveiro'), 'spawner_ext').find("list[@name='spawn_items']")
    for row in table:
        if row.get('comment').startswith('pt_reward_ordenanca_'):
            aveiro.append(deepcopy(row))
    assert len({x.get('List.ItemID') for x in aveiro}) == len(aveiro)


def palmela_choices():
    castle = building('palmela')
    _reward_queue(castle)
    parent = castle.find("instance_reference[@name='parent_pbg']").get('value')
    inherited = next(ext(root, 'ability_ext') for root in lineage('ebps', parent)
                     if ext(root, 'ability_ext') is not None)
    assert ext(castle, 'ability_ext') is None
    table = transplant(castle, inherited).find("list[@name='abilities']")
    assert len(table) == 0
    table.set('overrideParent', 'True')
    for upgrade in ext(castle, 'upgrade_ext').findall(".//instance_reference[@name='upgrade']"):
        bag = load('upgrade', upgrade.get('value')).find('group')
        assert bag.find(".//*[@name='ui_position_row']").get('value') != '3'

    # Reuse the Bell's stationary self-cast settings. SCAR owns reward selection.
    bell = ('abilities', 'pt_bell_of_the_feitoria')
    slots = ext(load('ebps', 'building_town_center'), 'ability_ext').find("list[@name='abilities']")
    for col, (unit, binding) in enumerate(CHOICES, 1):
        stem = 'pt_reconquista_' + unit
        key = ('abilities', stem)
        assert key not in created
        sources[key] = sources[bell]
        created[key] = deepcopy(created[bell])
        bag = created[key].find('group')
        field(bag, 'recharge_time', 1)
        position(bag, 3, col)
        bind_grid(bag, 3, col, binding)
        name = U[unit][0]
        icon = 'unit\\pt_' + unit + '_3'
        squad = created['sbps', 'pt_' + unit + '_3']
        assert squad.find(".//*[@name='icon_name']").get('value') == icon
        ui(bag, (name, 'Reconquista',
                 f'Select {name} as the next Reconquista reward. Accumulated points are kept.'), icon)
        for prop, value in (('validate_actions', 'False'), ('entity_tree', ''),
                            ('shared_timer', ''), ('shared_timer_player_wide', 'False')):
            assert bag.find(f"*[@name='{prop}']").get('value') == value
        entry = deepcopy(slots[col - 1])
        entry.set('value', ref(*key))
        entry.set('List.ListAction', 'Append')
        table.append(entry)
    assert len({entry.get('List.ItemID') for entry in table}) == 5
