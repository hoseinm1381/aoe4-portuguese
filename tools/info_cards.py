"""Read-only selection-panel descriptions. SCAR and weapons own the effects."""
import native
from native import ET, created, deepcopy, ext, load, ref, sources
from texts import A, B, BIC, ui
from units import ROSTER, _ext


def _card(key, title, description, icon, kind='Passive Ability'):
    # Dock has already stripped the donor tree, formatter and requirements.
    donor = ('abilities', 'pt_fishing_boats')
    target = ('abilities', 'pt_info_' + key)
    assert target not in created
    sources[target] = sources[donor]
    created[target] = deepcopy(created[donor])
    bag = created[target].find('group')
    ui(bag, (title, kind, description), icon)
    return ref(*target)


def _attach(category, stem, *cards):
    root = created[category, 'pt_' + stem]
    part = _ext(native, root, 'ability' if category == 'ebps' else 'squad_ability')
    table = part.find("list[@name='abilities']")
    if table is None:
        table = ET.SubElement(part, 'list', name='abilities')
    # Native append entries have no ParentItemID. Preserve inherited commands
    # and avoid reusing any slot already occupied on the receiving blueprint.
    slots = ext(load('ebps', 'building_unit_naval_fre'), 'ability_ext').find("list[@name='abilities']")
    used = {row.get('List.ItemID') for row in table}
    for path in cards:
        assert all(row.get('value') != path for row in table)
        slot = next(row for row in slots if row.get('List.ListAction') == 'Append'
                    and row.get('List.ItemID') not in used)
        entry = deepcopy(slot)
        entry.set('value', path)
        table.append(entry)
        used.add(entry.get('List.ItemID'))


def info_cards():
    active = {}
    for key in ('vow_of_the_order', 'anchored_broadside', 'bell_of_the_feitoria'):
        title, seconds, description = A[key]
        active[key] = _card(key, title, f'{description} Cooldown: {seconds} seconds.',
                            'ability\\pt_' + key, 'Active Ability')

    landmarks = {
        'guimaraes': 'Barracks Training',
        'alcobaca': 'Relic Income',
        'palmela': 'Reconquista',
        'foundry': 'Siege Production',
        'sintra': 'Royal Scholarship',
    }
    for key, title in landmarks.items():
        description = B[key][2]
        if key == 'sintra' and 'emplacement' not in description.lower():
            description += ' Emplacements do not count.'
        _attach('ebps', key, _card(key, title, description, 'building\\pt_' + BIC[key]))

    for key, start in (('feitoria', 20), ('aveiro', 40)):
        description = (f'Starts at {start} resources per minute. Every 10 resources deposited '
                       'add 0.5 per minute, up to 150 before bonuses. Half is Gold, a quarter '
                       'Food and a quarter Wood. Permanently gains an arrow at 50, 100 and '
                       '150 base income.')
        if key == 'aveiro':
            description += ' Does not count toward the Feitoria limit. Queues a free Ordenança on completion.'
        income = _card(key, 'Feitoria Income', description, 'building\\pt_' + BIC[key])
        _attach('ebps', key, income, active['bell_of_the_feitoria'])

    _attach('sbps', 'fishing_boat', ref('abilities', 'pt_fishing_boats'))
    _attach('sbps', 'scout', _card('scout', 'Age of Discovery',
                                   'Scouts and Fishing Boats gain 3 tiles of sight.',
                                   r'races\common\units\scout'))
    attacks = {
        'monteiro': ('Opening Javelin', 'Opens combat with a javelin that deals bonus damage against '
                     'cavalry and slows the target by 15% for 3 seconds. Further hits refresh '
                     'the duration. The slow does not stack.'),
        'ordenanca': ('Feitoria Guard', 'Within 6 tiles of a Feitoria or Aveiro Saltworks, gains '
                      '4 damage and 1 melee and ranged armor. This bonus does not stack. '
                      'Advances automatically each Age.'),
        'frontier_rider': ('Skirmishing Javelins', 'Deals 5, 7 or 9 bonus damage against ranged '
                           'units in the Feudal, Castle or Imperial Age respectively.'),
        'espingardeiro': ('Early Gunpowder', 'Available in the Castle Age. Fires at a range of '
                          '4.5 tiles for 23 damage per shot, rising to 32 at Elite.'),
        'organ_gun': ('Six-Shot Volley', 'Fires six shots in one second at a range of 4.25 tiles.'),
        'war_nau': ('Three-Shot Broadside', 'Fires three shots per broadside with bonus damage '
                    'against ships and buildings.'),
    }
    for unit, (_, _, _, first, tiers) in ROSTER.items():
        cards = []
        if unit in attacks:
            cards.append(_card(unit, *attacks[unit], f'unit\\pt_{unit}_{first}'))
        if unit == 'war_nau':
            cards.append(active['anchored_broadside'])
        if unit == 'knight_of_christ':
            cards.append(active['vow_of_the_order'])
        for tier in range(first, first + len(tiers)):
            stem = f'{unit}_{tier}'
            _attach('sbps', stem, *cards)
            if ('sbps', 'pt_reward_' + stem) in created:
                _attach('sbps', 'reward_' + stem, *cards)
