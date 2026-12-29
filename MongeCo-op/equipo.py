"""Equipo de personajes nuevos mediante la configuración nativa de DayZ."""
import re
import xml.etree.ElementTree as ET

VANILLA = 'Vanilla'
CUSTOM = 'Personalizado'
SLOTS = dict(Body='Torso', Legs='Pantalones', Feet='Calzado', Back='Mochila',
             Headgear='Cabeza', Gloves='Guantes', Vest='Chaleco', Mask='Máscara',
             Eyewear='Gafas', Hips='Cinturón', Armband='Brazalete',
             shoulderL='Hombro izquierdo', shoulderR='Hombro derecho', Cargo='Inventario')
SETS = {
    VANILLA: {},
    'Náufrago': dict(Body='TShirt_Green', Legs='Jeans_Blue', Feet='AthleticShoes_Black',
                     Cargo='BandageDressing Apple StoneKnife'),
    'Senderista': dict(Body='HikingJacket_Green', Legs='CargoPants_Green', Feet='HikingBootsLow_Black',
                       Back='TaloonBag_Green', Cargo='BandageDressing HuntingKnife Compass WaterBottle Apple Matchbox'),
    'Sanitario': dict(Body='ParamedicJacket_Blue', Legs='ParamedicPants_Blue', Feet='WorkingBoots_Brown',
                      Back='TaloonBag_Blue', Gloves='SurgicalGloves_Blue',
                      Cargo='BandageDressing BandageDressing TetracyclineAntibiotics PainkillerTablets SalineBagIV Apple'),
    'Cazador': dict(Body='HuntingJacket_Autumn', Legs='HunterPants_Autumn', Feet='HikingBoots_Brown',
                    Back='HuntingBag', shoulderL='Mosin9130 PUScopeOptic',
                    Cargo='Ammo_762x54 Ammo_762x54 HuntingKnife BandageDressing Canteen Compass'),
    'Militar completo': dict(Body='USMCJacket_Woodland', Legs='USMCPants_Woodland', Feet='MilitaryBoots_Black',
                             Back='AssaultBag_Green', Gloves='TacticalGloves_Black', Headgear='BallisticHelmet_Green',
                             Vest='PlateCarrierVest PlateCarrierPouches', Mask='BalaclavaMask_Black',
                             shoulderL='M4A1 M4_OEBttstck M4_PlasticHndgrd ACOGOptic',
                             Cargo='Mag_STANAG_30Rnd Mag_STANAG_30Rnd Mag_STANAG_30Rnd CombatKnife BandageDressing BandageDressing Canteen Compass TacticalBaconCan')
}


def catalog(mission):
    return sorted({node.attrib['name'] for node in ET.parse(mission/'db/types.xml').findall('type')})

def preset(fields):
    if not fields or set(fields) - set(SLOTS):
        raise ValueError('Revisa las posiciones de equipo.')
    attrs = dict(healthMin=1., healthMax=1., quantityMin=1., quantityMax=1.)
    result = dict(name='Monge', spawnWeight=1, characterTypes=[],
                  attachmentSlotItemSets=[], discreteUnsortedItemSets=[])
    for slot, raw in fields.items():
        names = raw.split()
        if not names:
            continue
        if len(names)>50 or any(not re.fullmatch('[A-Za-z0-9_]+', n) for n in names):
            raise ValueError('Revisa las clases de '+SLOTS[slot]+' (máximo 50 por campo).')
        item = dict(spawnWeight=1, attributes=attrs, simpleChildrenUseDefaultAttributes=True,
                    simpleChildrenTypes=names, complexChildrenTypes=[])
        if slot=='Cargo':
            result['discreteUnsortedItemSets'].append(dict(item,name='Suministros'))
        else:
            equip = dict(item,itemType=names.pop(0),quickBarSlot=-1)
            result['attachmentSlotItemSets'].append(dict(slotName=slot, discreteItemSets=[equip]))
    if not result['attachmentSlotItemSets']:
        raise ValueError('Elige al menos una prenda o un objeto equipado.')
    return result
