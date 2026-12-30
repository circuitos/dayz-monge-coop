"""Inicio de mundo. Sin datos de cuenta en el perfil portable."""
import re
import mapas
from pathlib import Path

BASE=Path(__file__).resolve().parent
CATALOGO=mapas.terreno().catalogo
MODOS=('Vanilla','Cercana','Conjunta','Conjunta en ubicación')
MARCA='MongeInicio110.txt'
ORIGEN='MongeOrigen112.json'


def defecto():
    return dict(modo=MODOS[2],distancia=9,ventana=300,radio=150,lugares=[],puntos=[])


def validar(d,mapa=None):
    terreno=mapas.terreno(mapa)
    catalogo=terreno.catalogo
    if not isinstance(d,dict) or set(d)-{'volver','anterior'}!=set(defecto()) or d['modo'] not in MODOS[2:]:
        raise ValueError('Configuración de inicio desconocida.')
    if type(d.get('volver',True)) is not bool or ('anterior' in d and
            (not d.get('volver',True) or not isinstance(d['anterior'],str) or d['anterior'] not in catalogo)):
        raise ValueError('Revisa el punto de regreso.')
    for k,lo,hi in [('distancia',5,20),('ventana',30,1800),('radio',30,500)]:
        if type(d[k]) is not int or not lo<=d[k]<=hi:
            raise ValueError(f'Inicio · {k} entre {lo} y {hi}.')
    sitios,pts=d['lugares'],d['puntos']
    if not isinstance(sitios,list) or not all(isinstance(n,str) and n in catalogo for n in sitios):
        raise ValueError('Ubicación desconocida.')
    if not isinstance(pts,list) or len(pts)>30 or not all(isinstance(p,list) and len(p)==2 and
            all(type(v) is int and 0<v<terreno.lado for v in p) for p in pts):
        raise ValueError('Elige hasta 30 puntos X/Z dentro de '+terreno.nombre+'.')
    todos=centros(d,mapa)
    if len(set(map(tuple,todos)))!=len(todos):
        raise ValueError('Hay ubicaciones repetidas.')
    if d['modo']==MODOS[3] and not todos:
        raise ValueError('Selecciona al menos una ubicación o marca un punto en el mapa.')


def centros(d,mapa=None):
    return [mapas.terreno(mapa).catalogo[k]['centro'] for k in d['lugares']]+d['puntos']


def integrar(base,d,mapa=None):
    if not d:
        return base
    validar(d,mapa)
    texto=base.decode('utf8')
    patron=r'override\s+PlayerBase\s+CreateCharacter\s*\(\s*PlayerIdentity identity,\s*vector pos,\s*ParamsReadContext ctx,\s*string characterName\s*\)\s*\{'
    firmas=list(re.finditer(patron,texto))
    if len(firmas)!=1 or 'MongeInicio' in texto:
        raise ValueError('CreateCharacter no reconocido. Se conserva init.c.')
    m=firmas[0]
    eleccion='return original;'
    if d['modo']==MODOS[3]:
        puntos=', '.join(f'"{x} 0 {z}"' for x,z in centros(d,mapa))
        eleccion='array<vector> zonas = {'+puntos+'};\n        return zonas.GetRandomElement();'
    bloque=(BASE/'inicio.c').read_text('utf8').replace('@ZONAS@',eleccion).replace('@MARCA@',MARCA)
    bloque=bloque.replace('@ORIGEN@',ORIGEN).replace('@VOLVER@',str(d.get('volver',True)).lower())
    lado=mapas.terreno(mapa).lado
    bloque=bloque.replace('@LADO@',str(lado)).replace('@BORDE@',str(lado-5))
    clase,bloque=bloque.split('// CUERPO\n')
    for k in ('distancia','radio','ventana'):
        bloque=bloque.replace('@'+k+'@',str(d[k]))
    return (clase+texto[:m.start()]+bloque+'\n    '+m.group()+'\n        pos = MongeInicio(identity, pos);'+texto[m.end():]).encode('utf8')
