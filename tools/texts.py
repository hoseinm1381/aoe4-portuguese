"""English strings shared between native buttons and the selected-building UI."""
import csv
from native import *
TEXT={1:'Portuguese',2:'Choose English as a human player to command the Portuguese. Expand with Feitorias and deploy gunpowder units in the Castle Age.',3:'Portuguese | Standard'}
for i,s in enumerate(['Reconquista','Frontier Rider','Monteiro','Ordenança','Knight of Christ','Espingardeiro','Choose the reward at Palmela Castle. Earn one point per 10 resources of enemy units killed.','Population limit','Feitoria','Arrows'],9801): TEXT[i]=s
TEXT.update({9811:'Aveiro Saltworks',9812:'+1',9813:'+2',9814:'Vow of the Order',9815:'Anchored Broadside',9816:'Bell of the Feitoria'})
U={
'ordenanca':('Ordenança','Heavy Melee Infantry',r'Armored infantry that upgrades automatically each Age.\r\n+ Braces against cavalry charges\r\n+ Gains +{age} damage and +1 melee and ranged armor near a Feitoria or Aveiro Saltworks\r\n- Training reduces base income by 12 per minute\r\n- Vulnerable to Crossbowmen'),
'monteiro':('Monteiro','Light Melee Infantry',r'Fast infantry that throw a javelin before closing in with a two-handed club.\r\n+ Opening throw slows the target by 15% for 3 seconds\r\n+ Throw deals bonus damage to cavalry\r\n- Cannot brace against charges\r\n- No armor'),
'frontier_rider':('Frontier Rider','Light Ranged Cavalry',r'Mounted skirmisher armed with javelins.\r\n+ Bonus damage against ranged units\r\n+ High ranged armor\r\n- Short range\r\n- Vulnerable to Spearmen'),
'knight_of_christ':('Knight of Christ','Heavy Melee Cavalry',r'Armored cavalry that heals nearby allies with each melee strike.\r\n+ Powerful charge\r\n+ Vow of the Order doubles healing and increases armor\r\n- Cannot heal itself\r\n- Vulnerable to Spearmen and Crossbowmen'),
'espingardeiro':('Espingardeiro','Light Ranged Gunpowder Infantry',r'Gunpowder infantry available in the Castle Age.\r\n+ High damage per shot\r\n+ Effective against armored units\r\n- Short range\r\n- No armor'),
'organ_gun':('Organ Gun','Gunpowder Siege Engine',r'Fires six shots in rapid succession.\r\n+ Effective against groups of infantry\r\n+ High melee armor\r\n- Short range\r\n- Long reload'),
'war_nau':('War Nau','Gunpowder Warship',r'Fast warship that fires three-shot broadsides.\r\n+ Bonus damage against ships and buildings\r\n+ Anchored Broadside increases range by 25%\r\n- Moves 30% slower while anchored')}
# Official UI extra_text IDs. The game resolves these in the player's locale.
ECONOMIC_II, MILITARY_II = 11191387, 11202513
RELIGIOUS_III, DEFENSIVE_III = 11195006, 11185348
MILITARY_IV, TECHNOLOGY_IV = 11185349, 11185325
B={
'feitoria':('Feitoria','Economic Building',r'Accepts all resources. Generates 20 resources per minute. For every 10 resources dropped off here, income rises by 0.5 per minute, up to 150.\r\nGains a permanent arrow at 50, 100 and 150 base income. Queuing an Ordenança reduces base income by 12 per minute. Cancel to recover the cost.\r\nBuild at least 8 tiles from your Capital Town Center, other Feitorias and Aveiro Saltworks.'),
'aveiro':('Aveiro Saltworks',ECONOMIC_II,r'Acts as a Feitoria, provides 10 Population and starts at 40 resources per minute. Does not count toward the Feitoria limit.\r\nAutomatically trains one free Ordenança in 45 seconds when queue space and Population allow.\r\nBuild at least 8 tiles from your Capital Town Center and other Feitorias.'),
'guimaraes':('Guimarães Armory',MILITARY_II,'Acts as a Barracks. All Barracks train infantry 10% faster and for 10% fewer resources.'),
'alcobaca':('Alcobaça Monastery',RELIGIOUS_III,'Acts as a Monastery. Each Relic stored here increases income and maximum income at Feitorias and Aveiro Saltworks by 5%. Holds up to 3 Relics.'),
'palmela':('Palmela Castle',DEFENSIVE_III,r'Acts as a Keep. Choose a unit to train for free through Reconquista.\r\nEarn 1 point for every 10 resources worth of enemy units you kill. Once enough points are earned, the chosen unit trains in 3 seconds when queue space and Population allow.'),
'foundry':('Portas da Cruz Foundry',MILITARY_IV,'Acts as a Siege Workshop. All Siege Workshops train siege engines 30% faster and for 50% less Wood.'),
'sintra':('Sintra Palace',TECHNOLOGY_IV,r'Acts as a University. Each technology you research increases income and maximum income at Feitorias and Aveiro Saltworks by 1%.\r\nIncludes earlier research. Excludes Age advancements and emplacements.'),
'batalha':('Batalha Monastery','Wonder','Build and defend this Wonder to win when Wonder Victory is enabled.')}
BIC=dict(zip(B,['feitoria','aveiro_saltworks','guimaraes_armory','alcobaca_monastery','palmela_castle','portas_da_cruz_foundry','sintra_palace','batalha_monastery']))
T={
'aljubarrota_marksmen':('Aljubarrota Marksmen','feitoria',2,0,50,125,'Archers and Crossbowmen within 6 tiles of a Feitoria or Aveiro Saltworks gain 2 ranged armor and attack 15% faster.'),
'light_cavalry_charter':('Light Cavalry Charter','stable',2,50,0,125,'Horsemen cost 10 less Food and deal 1 additional damage.'),
'ordenanca_drill':('Ordenança Drill','feitoria',3,150,0,350,'Reduces the attack interval of Ordenança from 1.875 to 1.25 seconds.'),
'feitoria_trade_routes':('Feitoria Trade Routes','feitoria',3,0,100,250,'Traders and Trade Ships move 5% faster for each completed Feitoria, including Aveiro Saltworks.'),
'montante':('Montante','barracks',3,150,0,350,'Equip Men-at-Arms with greatswords that deal +3 melee damage and strike nearby enemies for reduced damage.'),
'royal_charters':('Royal Charters','feitoria',3,0,200,500,'Increases the Feitoria build limit by 2.'),
'nau_broadsides':('Nau Broadsides','dock',4,150,0,350,'Gunpowder warships attack 15% faster and gain 20% Health.')}
FISHING_BOATS=('Atlantic Mariners','Passive Ability','Fishing Boats move 25% faster (1.875 tiles per second). Age of Discovery grants them +3 tiles of sight.')
A={
'feitoria_influence':('Feitoria Influence',0,r'Buildings marked with the Influence icon gain +40% maximum Health within 2 tiles.\r\nWithin 6 tiles, Ordenança gain +1/+2/+3/+4 damage by Age and +1 melee and ranged armor. With Aljubarrota Marksmen, Archers and Crossbowmen gain 2 ranged armor and attack 15% faster.\r\nBonuses from Feitorias and Aveiro Saltworks do not stack.'),
'vow_of_the_order':('Vow of the Order',45,'For 8 seconds, Healing Strike restores 2 Health per strike and this unit gains 1 melee and ranged armor.'),
'anchored_broadside':('Anchored Broadside',90,'Increases range by 25% and reduces movement speed by 30% for 15 seconds.'),
'bell_of_the_feitoria':('Bell of the Feitoria',60,'For 10 seconds, increases sight and arrow range by 30% and arrow damage by 50%.'),
'healing_strike':('Healing Strike',0,'Each successful melee strike restores 1 Health to all friendly land units within 2 tiles, including workers and siege engines. Does not heal this Knight. Vow of the Order doubles the healing.'),
'montante_passive':('Montante',0,'Greatsword attacks deal +3 melee damage. Additional enemies caught in the swing take 30%, 20% or 10% damage at increasing distances. Does not affect torches.')}
def loc(s):
    if s not in TEXT.values():
        # Retire the three old age labels without renumbering later strings.
        key=next(i for i in range(100+len(TEXT),9801) if i not in TEXT and i not in (183,188,192))
        TEXT[key]=s
    return str(next(i for i in TEXT if TEXT[i]==s))
def bind_label(node,text):
    if isinstance(text,int):
        node.attrib.pop('mod',None)
        node.attrib.update(value=str(text),overrideParent='True')
    else:
        node.attrib.update(value=loc(text),mod=GUID,overrideParent='True')

def ui(part,triple,icon):
    keys=dict(zip(('screen_name','extra_text','help_text'),triple))
    for e in part.iter():
        k=e.get('name')
        if e.tag=='locstring' and k in keys:
            bind_label(e,keys[k])
        if e.tag=='file' and k=='icon_name' and icon:
            e.attrib.update(value=icon,overrideParent='True')
def write():
    # Short world labels for the native hint point. Reserve fixed keys after
    # assigning the regular strings so existing blueprint references stay stable.
    for seconds in range(1,11):
        TEXT[9820+seconds]=f'Bell  ·  {seconds}s'
    for lang in ('en','es'):
        f=ASSETS/f'locdb/Portuguese_{lang}.csv'
        with f.open(encoding='utf-8-sig',newline='') as stream: header=next(csv.reader(stream))
        assert len(header)==(7 if lang=='en' else 3)
        with f.open('w',encoding='utf8',newline='') as stream:
            w=csv.writer(stream)
            w.writerow(header)
            for i,s in sorted(TEXT.items()):w.writerow([i,'','','','','',s] if lang=='en' else [i,s,s])

