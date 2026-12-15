"""Audit the authored Portuguese icon-to-menu links. Run after tools/generate.py."""
import csv
from landmark_labels import LANDMARK_LABELS
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, ImageChops, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'mod/Portuguese/assets'
ICONS = ASSETS / 'ui/icons'
INSTANCES = ASSETS / 'attrib/instances'
GUID = ET.parse(ASSETS / 'attrib/Portuguese.xml').getroot().get('guid')

# Design expectations are intentionally independent of the generator's tables.
UNITS = {
    'ordenanca': ('Ordenança', 1, 4, ('feitoria', 'aveiro')),
    'frontier_rider': ('Frontier Rider', 2, 4, ('range',)),
    'monteiro': ('Monteiro', 2, 4, ('barracks', 'guimaraes')),
    'knight_of_christ': ('Knight of Christ', 3, 4, ('stable',)),
    'espingardeiro': ('Espingardeiro', 3, 4, ('range',)),
    'organ_gun': ('Organ Gun', 3, 4, ('workshop', 'foundry')),
    'war_nau': ('War Nau', 3, 3, ('dock',)),
}
BUILDINGS = {
    'aveiro': ('Aveiro Saltworks', 'aveiro_saltworks'),
    'guimaraes': ('Guimarães Armory', 'guimaraes_armory'),
    'alcobaca': ('Alcobaça Monastery', 'alcobaca_monastery'),
    'palmela': ('Palmela Castle', 'palmela_castle'),
    'sintra': ('Sintra Palace', 'sintra_palace'),
    'foundry': ('Portas da Cruz Foundry', 'portas_da_cruz_foundry'),
    'feitoria': ('Feitoria', 'feitoria'),
    'batalha': ('Batalha Monastery', 'batalha_monastery'),
}
TECHS = {
    'aljubarrota_marksmen': ('Aljubarrota Marksmen', 2, ('feitoria', 'aveiro')),
    'light_cavalry_charter': ('Light Cavalry Charter', 2, ('stable',)),
    'ordenanca_drill': ('Ordenança Drill', 3, ('feitoria', 'aveiro')),
    'feitoria_trade_routes': ('Feitoria Trade Routes', 3, ('feitoria', 'aveiro')),
    'royal_charters': ('Royal Charters', 3, ('feitoria', 'aveiro')),
    'montante': ('Montante', 3, ('barracks', 'guimaraes')),
    'nau_broadsides': ('Nau Broadsides', 4, ('dock',)),
}
ABILITIES = {
    'bell_of_the_feitoria': ('Bell of the Feitoria', 'ebps', ('feitoria', 'aveiro')),
    'vow_of_the_order': ('Vow of the Order', 'sbps', ('knight_of_christ_3', 'knight_of_christ_4')),
    'anchored_broadside': ('Anchored Broadside', 'sbps', ('war_nau_3',)),
}
AGES = {2: r'upgrade\dev\ages\feudal_age', 3: r'upgrade\dev\ages\castle_age',
        4: r'upgrade\dev\ages\imperial_age'}

issues = []
icons = set()
slots = {}
blueprints = {}


def check(condition, detail):
    if not condition:
        issues.append(detail)


def reference(kind, name):
    return rf'{kind}\portuguese\pt_{name}'


def load(kind, name):
    key = reference(kind, name)
    if key not in blueprints:
        path = INSTANCES / kind / 'portuguese' / f'pt_{name}.xml'
        if not path.exists():
            issues.append(f'Missing {key}')
            blueprints[key] = ET.Element('missing')
        else:
            root = ET.parse(path).getroot()
            for field in root.iter('instance_reference'):
                if '\\portuguese\\' in field.get('value', ''):
                    check(field.get('mod') == GUID, f'{key}: unqualified {field.get("value")}')
            blueprints[key] = root
    return blueprints[key]


def csv_rows(locale):
    with (ASSETS / 'locdb' / f'Portuguese_{locale}.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, strict=True))
    result = {r['ID']: r for r in rows}
    check(len(result) == len(rows), f'Duplicate IDs in {locale}')
    return result


def values(root, key):
    return [e.get('value', '') for e in root.iter() if e.get('name') == key]


@lru_cache(None)
def artwork(slug, category):
    source = ROOT / 'assets/infographic/icons' / (slug.replace('_', '-') + '.png')
    with Image.open(source) as image:
        rgba = image.convert('RGBA')
        bounds = rgba.getchannel('A').point(lambda a: 255 if a >= 16 else 0).getbbox()
        box = {'unit': (76, 70), 'technology': (78, 78)}.get(category, (74, 74))
        return ImageOps.contain(rgba.crop(bounds), box, Image.Resampling.LANCZOS)


def check_image(image, icon):
    # Compare artwork separately from the age marks to catch swapped unit portraits.
    category, slug = icon.split('/pt_')
    if category == 'ability' and slug in ('aura_guard', 'aura_marks'):
        alpha = image.getchannel('A')
        check(alpha.getpixel((0, 0)) == 0, f'{icon}: expected a transparent background')
        small = alpha.resize((24, 24), Image.Resampling.LANCZOS)
        check(sum(small.histogram()[160:]) > 90, f'{icon}: missing card-size emblem')
        return
    if category == 'technology' and slug.startswith('upgrade_'):
        age = int(slug[-1])
        bars = [image.getpixel((50 + 12 * k, 8))[0] > 180 for k in range(4)]
        check(bars == [k < age for k in range(4)], f'{icon}: incorrect upgrade tier')
        check(image.getpixel((13, 9))[0] > 180 and image.getpixel((7, 15))[0] > 180,
              f'{icon}: missing upgrade arrow')
        body = image.crop((0, 20, 96, 96)).getchannel('A').point(lambda a: 255 if a > 200 else 0)
        check(body.histogram()[255] > 1200, f'{icon}: missing upgrade emblem')
        return
    unit = category == 'unit'
    expected = artwork(slug.rsplit('_', 1)[0] if unit else slug, category)
    x = (96 - expected.width) // 2
    y = (96 - expected.height) // 2 + (2 if unit else 0)
    actual = image.crop((x, y, x + expected.width, y + expected.height))
    # Shadow changes partially transparent pixels. Compare opaque artwork exactly.
    opaque = expected.getchannel('A').point(lambda a: 255 if a == 255 else 0)
    if category == 'building' and slug not in ('feitoria','batalha_monastery'):
        # Match the original silhouette independently of the simplified lighting.
        mask = expected.getchannel('A')
        missing = ImageChops.subtract(mask, actual.getchannel('A'))
        check(missing.getextrema()[1] == 0, f'{icon}: lost the source silhouette')
        colors = {actual.getpixel((x,y))[:3] for y in range(actual.height) for x in range(actual.width) if opaque.getpixel((x,y))}
        check(4 <= len(colors) <= 5, f'{icon}: expected four or five broad tones')
        contour = ImageChops.difference(mask, actual.getchannel('A'))
        check(ImageStat.Stat(contour).mean[0] < 20, f'{icon}: altered outline')
    else:
        delta = ImageStat.Stat(ImageChops.difference(actual, expected), opaque)
        check(max(delta.mean) < 1, f'{icon}: artwork does not match the original infographic PNG')
    check(ImageChops.subtract(actual.getchannel('A'), expected.getchannel('A')).getextrema()[1] > 30,
          f'{icon}: missing artwork shadow')
    framed = category == 'building' and slug != 'feitoria'
    for edge in (3, 4, 91, 92):
        for pos in range(3, 93):
            for point in ((edge, pos), (pos, edge)):
                r, g, b, a = image.getpixel(point)
                if (r >= 200 and r > g > b and a >= 240) != framed:
                    check(False, f'{icon}: unexpected frame state at {point}')
                    return
    if unit:
        age = 0 if slug == 'war_nau_3' else int(icon[-1])
        bars = [image.getpixel((50 + 12 * k, 8))[0] > 180 for k in range(4)]
        check(bars == [k < age for k in range(4)], f'{icon}: incorrect gold bars {bars}')


def ui(kind, name, title, icon):
    root = load(kind, name)
    path = icon + '.png'
    if path not in icons:
        icons.add(path)
        with Image.open(ICONS / path) as im:
            check(im.mode == 'RGBA' and im.size == (96, 96) and im.format == 'PNG',
                  f'{path}: expected a 96x96 RGBA PNG')
            check(im.convert('RGBA').crop((0, 16, 96, 96)).getchannel('A').getbbox(), f'{path}: empty')
            check_image(im.convert('RGBA'), icon)
    check(values(root, 'icon_name') == [icon.replace('/', '\\')], f'{kind}/{name}: expected icon {icon}')
    for key in ('screen_name', 'extra_text', 'help_text'):
        fields = list(root.iterfind(f".//locstring[@name='{key}']"))
        check(fields, f'{kind}/{name}: missing {key}')
        for field in fields:
            ident = field.get('value')
            if kind == 'ebps' and name in LANDMARK_LABELS and key == 'extra_text':
                check(not field.get('mod') and ident == str(LANDMARK_LABELS[name][0]),
                      f'{name}: incorrect official landmark class {ident}')
                continue
            text = en.get(ident, {}).get('Text', '')
            second = es.get(ident, {})
            check(field.get('mod') == GUID and text.strip(), f'{kind}/{name}: invalid {key} {ident}')
            check(second.get('SourceText') == text and second.get('TranslatedText', '').strip(),
                  f'{kind}/{name}: invalid fallback {key} {ident}')
            if key == 'screen_name':
                check(text == title, f'{kind}/{name}: {text!r} expected {title!r}')
    return root


def register(building, row, family):
    position = tuple(next(iter(values(row, f'ui_position_{axis}')), '') for axis in ('row', 'column'))
    check(all(n.isdigit() and int(n) > 0 for n in position), f'{building} {family}: bad position {position}')
    menu = next(iter(values(row,'ui_menu')), '')
    old = slots.setdefault((building, menu, position), family)
    check(old == family, f'{building} {position}: {old} overlaps {family}')


def requirements(root):
    return [(node.get('value'), gate.find("*[@name='is_present']").get('value') == 'True')
            for gate in root.iter('template_reference')
            for node in gate.findall("instance_reference[@name='upgrade_name']")]


def research(key, title, icon, age, producers, family, previous=None):
    root = ui('upgrade', key, title, icon)
    gates = [(AGES[age], True), (reference('upgrade', key), False)]
    if previous:
        gates.append((reference('upgrade', previous), True))
    check(sorted(requirements(root)) == sorted(gates), f'{key}: wrong research requirements')
    if family.startswith('upgrade_'):
        check(r'upgrade_unit_tiers\general' in values(root, 'ActionTree_OpeningBranch'),
              f'{key}: missing native unit tier action')
    for producer in producers:
        building = load('ebps', producer)
        listing = building.findall(".//list[@name='standard_upgrades']/instance_reference")
        check(sum(item.get('value') == reference('upgrade', key) for item in listing) == 1,
              f'{producer}: missing or duplicate research {key}')
        register(producer, root, family)


def check_unit(key, title, first, last, producers):
    auto = key == 'ordenanca'

    def gate(age):
        return AGES[age] if auto or age == first else reference('upgrade', f'upgrade_{key}_{age}')

    for age in range(first, last + 1):
        name = f'{key}_{age}'
        icon = 'unit/pt_' + name
        prefix = '' if auto or age == first else 'Veteran ' if age == 3 else 'Elite '
        squad = ui('sbps', name, prefix + title, icon)
        ui('ebps', name, prefix + title, icon)
        if key in ('monteiro','frontier_rider','ordenanca','knight_of_christ','espingardeiro'):
            for category in ('sbps','ebps'):
                ui(category, 'reward_' + name, prefix + title, icon)
                if auto:
                    ui(category, 'reward_aveiro_' + name, prefix + title, icon)
        members = squad.findall(".//list[@name='unit_list']/group/instance_reference[@name='type']")
        check([el.get('value') for el in members] == [reference('ebps', name)], f'{name}: wrong squad composition')
        expected = [(gate(age), True)] if age > 1 else []
        if age < last:
            expected.append((gate(age + 1), False))
        if auto:
            expected.append((reference('upgrade', 'ordenanca_ready'), True))
        check(sorted(requirements(squad)) == sorted(expected), f'{name}: wrong tier or training gates')
        if prefix:
            prior = f'upgrade_{key}_{age - 1}' if age > first + 1 else None
            research('upgrade_' + name, prefix + title, 'technology/pt_upgrade_' + name,
                     age, producers, 'upgrade_' + key, prior)
        for producer in producers:
            rows = load('ebps', producer).findall(".//list[@name='spawn_items']/*")
            matches = [r for r in rows if reference('sbps', name) in values(r, 'squad')]
            check(len(matches) == 1, f'{producer}: expected exactly one {name} button')
            for row in matches:
                link = gate(age + 1) if age < last and not auto else ''
                check(values(row, 'linked') == [link], f'{producer}: incorrect next upgrade for {name}')
                register(producer, row, key)
        entity = load('ebps', name)
        tiers = entity.findall(".//list[@name='tier_group']/*")
        for target in range(age + 1, last + 1):
            new = f'{key}_{target}'
            matches = [t for t in tiers if gate(target) in values(t, 'statetree_tier_requirements_pbg')]
            check(len(matches) == 1, f'{name}: expected one native transition to {new}')
            for row in matches:
                for kind, field in (('ebps', 'entity'), ('sbps', 'squad')):
                    check(values(row, 'statetree_tier_pgb_upgrade_target_' + field) == [reference(kind, new)],
                          f'{name}: broken {field} transition to {new}')


def check_buildings():
    menus = load('sbps', 'villager').findall(".//list[@name='construction_items']")
    pages = ('feitoria', 'aveiro guimaraes', '', 'alcobaca palmela', '', 'foundry sintra', 'batalha')
    check(len(menus) == len(pages), f'Unexpected number of villager pages: {len(menus)}')
    for index, names in enumerate(pages):
        for key in names.split():
            title, slug = BUILDINGS[key]
            building = ui('ebps', key, title, 'building/pt_' + slug)
            pages_found = [i for i, menu in enumerate(menus) if reference('ebps', key) in values(menu, 'ebp')]
            check(pages_found == [index], f'{key}: villager menu pages {pages_found}, expected [{index}]')
            if index in (1, 3, 5):
                age = (index + 3) // 2
                pair = set(reference('ebps', other) for other in names.split())
                exclusions = {v for v in values(building, 'structure_name') if v != reference('ebps', 'capital')}
                check(exclusions == pair, f'{key}: wrong competing landmark for Age {age}')
                expected = [(AGES[age], False)]
                if age > 2:
                    expected.append((AGES[age - 1], True))
                check(sorted(requirements(building)) == sorted(expected), f'{key}: incorrect age {age} landmark gates')
            elif key == 'batalha':
                check((AGES[4], True) in requirements(building), 'Batalha must require Imperial Age')


if __name__ == '__main__':
    en, es = csv_rows('en'), csv_rows('es')
    check_buildings()
    for key, (title, category, actors) in ABILITIES.items():
        ui('abilities', key, title, 'ability/pt_' + key)
        for actor in actors:
            abilities = load(category, actor).findall(".//list[@name='abilities']/instance_reference")
            check(sum(a.get('value') == reference('abilities', key) for a in abilities) == 1,
                  f'{actor}: missing or duplicate {key}')
    for key, (title, age, producers) in TECHS.items():
        research(key, title, 'technology/pt_' + key, age, producers, key)
    for key, unit in UNITS.items():
        check_unit(key, *unit)
    ui('abilities', 'info_guard', 'Feitoria Guard (Active)', 'ability/pt_aura_guard')
    ui('abilities', 'info_marks', 'Aljubarrota Marksmen (Active)', 'ability/pt_aura_marks')
    with Image.open(ICONS / 'ability/pt_aura_guard.png') as guard, Image.open(ICONS / 'ability/pt_aura_marks.png') as marks:
        masks = [im.getchannel('A').resize((24, 24), Image.Resampling.LANCZOS) for im in (guard, marks)]
        check(ImageStat.Stat(ImageChops.difference(*masks)).mean[0] > 40, 'Indistinct aura silhouettes')
    actual = {f.relative_to(ICONS).as_posix() for f in ICONS.rglob('*.png')}
    flag = 'pt_five_shields.png'
    check(len(icons) == 44 and icons | {flag} == actual, f'Unexpected icon difference: {actual ^ (icons | {flag})}')
    with Image.open(ICONS / flag) as im:
        check(im.mode == 'RGBA' and im.size == (220,124), 'Invalid five-shield flag texture')
    squads = list((INSTANCES / 'sbps/portuguese').glob('*.xml'))
    check(len(squads) == 69, 'Unexpected squad count')
    for path in squads:
        root = ET.parse(path)
        overrides = root.findall(".//list[@name='race_list']/group/group[@name='info']/file[@name='flag_icon_override']")
        check(len(overrides) == 1 and overrides[0].get('value') == Path(flag).stem
              and overrides[0].get('overrideParent') == 'True', f'{path.stem}: missing squad flag')
    check(not any('flag_icon' in f.read_text(encoding='utf-8-sig') for f in (ASSETS/'scar').rglob('*.scar')),
          'A SCAR override can mask the native squad flag')
    print('Verified the five-shield icon on all 69 Portuguese squad cards.')
    upgrades = {p.read_bytes() for p in (ICONS / 'technology').glob('pt_upgrade_*.png')}
    check(len(upgrades) == 7, 'Expected seven distinct upgrade emblems')
    if issues:
        raise SystemExit('\n'.join(issues))
    print('PASS: 44 icons, 17 unit tiers, 7 tier upgrades, 7 technologies, 8 buildings, 3 abilities, 2 aura emblems')
    print('Checked menu links, requirements, squad composition, transitions and both locdb files.')
