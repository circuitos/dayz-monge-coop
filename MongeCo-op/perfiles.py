"""Formato portable de partida y reparto de patrullas de Expansion."""
import copy
import json
from pathlib import Path
import equipo
import jugadores
import inicio
import mapas
import interior
import conducta as ia19

BASE = Path(__file__).resolve().parent
BIB = BASE/'Configuraciones'
LEVELS = {'Exploración':(2,1,1),'Equilibrado':(3,3,2),'Intenso':(4,3,3)}
ACTIVO='Chernarus Activo'
PERIMETRO='Perímetro de Guerra'
CONTROL='Perímetro de Guerra · 28'
GUERRA=(CONTROL,PERIMETRO)
NWAF=(4550,10300)
RADIO=2500
DENSA='Livonia Densa'
SWAROG='Perímetro de Swarog'
GUERRAS=(*GUERRA,SWAROG)
LATENTE=interior.NIVEL
POR_MAPA={mapas.CHERNARUS:[*LEVELS,ia19.VIVO,ACTIVO,*GUERRA,LATENTE],mapas.LIVONIA:[*LEVELS,DENSA,SWAROG]}
NIVELES=POR_MAPA[mapas.CHERNARUS]
# Segundos de reaparición y de espera. Expansion revisa cada patrulla cada 5 s.
RAPIDO=45
RELEVO=30


def perimetro(nivel):
    # Posiciones X/Z de cfgeventspawns.xml, sin vínculos a edificios del resto del mapa.
    # Facción, rol, cupos 28/40, tamaño y orígenes independientes.
    zonas=[
        ('Civilian','Civil',3,4,1,2,[[2798,9871],[4045,11620],[5867,11512],[3752,8903],[5710,8666],[3721,10298],[4066,9342],[5276,10581]]),
        ('Raiders','Bandido solitario',4,4,1,1,[[2512,11006],[3275,9367],[6900,9868],[4478,12219],[3689,8255],[5690,11852],[4120,10454]]),
        ('Raiders','Banda organizada',2,3,2,3,[[3323,10626],[5745,9286],[5176,8587],[4810,12710],[4463,9796]]),
        ('West','Militar',1,2,2,3,[[4801,10664],[3952,11095],[4308,8578]]),
        ('East','Militar',1,1,2,3,[[5258,9790],[2903,11594]]),
        ('Mercenaries','Mercenario',1,2,2,2,[[4552,11487],[2992,10144],[6298,9012],[4577,10866]]),
        ('Guards','Guardia',1,2,2,2,[[3518,9123],[5848,10116],[2334,10266]]),
        (SNIPER_ROLE,'Francotirador',2,2,1,1,[[4832,10236],[5339,11768]])]
    if nivel==SWAROG:
        # Lukow tiene gas permanente. Swarog y Nadbór quedan fuera de las áreas contaminadas fijas.
        zonas=[
            ('Civilian','Civil',4,4,1,2,[[6383,3868],[5722,4035],[5925,5013],[3159,2952],[6783,4831]]),
            ('Raiders','Bandido solitario',4,4,1,1,[[6377,4695],[7248,2937],[3084,2534],[7647,2681],[6024,662]]),
            ('Raiders','Banda organizada',4,4,2,3,[[5306,3676],[6868,4171],[7188,3714],[3503,4181],[4889,856]]),
            ('West','Militar',3,3,2,3,[[5080,2137],[5682,3731],[5424,1501]]),
            ('East','Militar',2,2,2,3,[[4742,2553],[4933,3242]]),
            ('Mercenaries','Mercenario',2,2,2,2,[[5522,4905],[7322,2621],[4495,4810]]),
            ('Guards','Guardia',1,1,2,2,[[6056,4021],[3369,2087]]),
            (SNIPER_ROLE,'Francotirador',2,2,1,1,[[6508,3161],[3906,2211]])]
    rows=[]
    for fac,rol,base,alto,lo,hi,puntos in zonas:
        r=fila(fac,base if nivel==CONTROL else alto)
        fijo=fac==SNIPER_ROLE
        r.update(ia19.modelo(rol),puntos=puntos,min=lo,max=hi,prob=100,
                 ruta='ROAMING' if fijo else 'ROAMING_LOCAL',
                 desde=800 if fijo else 400,hasta=1600 if fijo else 1500,
                 retirada=1950 if fijo else 1800,espera=RELEVO,reaparicion=120 if fijo else RELEVO)
        if fac=='Mercenaries':
            r['hasta']=1550
        if fac=='Guards':
            r['conducta'].update(puesto='Mantener posición',Speed='STATIC')
        # Menos convergencia sobre el primer disparo. Se conserva el recorrido local de Expansion.
        if rol in ia19.PERIMETROS:
            ia19.discreta(r)
        rows.append(r)
    return rows


def acudir(r,metros):
    # Los disparos atraen a quienes combaten. Civiles, guardias y tiradores conservan su límite.
    if r['conducta']['rol'] not in ('Civil','Guardia','Francotirador'):
        r['conducta']['NoiseInvestigationDistanceLimit']=metros


def activo():
    rows=ia19.vivo(fila)
    puntos=[v['origen'] for v in inicio.CATALOGO.values()]
    # Refuerzo costero de cfgeventspawns.xml para las salidas nativas.
    puntos.extend([[13059,7051],[9896,1842],[14026,14267]])
    for i,r in enumerate(rows[:3]):
        r.update(puntos=puntos[i::3],prob=(90,100,85)[i],desde=450,hasta=1450,
                 retirada=1850)
    rows[3].update(desde=600,hasta=1550,retirada=1950)
    for r in rows: acudir(r,600)
    return rows


def densa():
    # Livonia ocupa menos terreno que Chernarus y recibe más patrullas simultáneas.
    malla=mapas.MALLA_LIVONIA
    bases=[v['origen'] for v in mapas.terreno(mapas.LIVONIA).catalogo.values() if v['categoria']=='Bases militares']
    rows=[]
    for fac,rol,n,lo,hi,puntos in [
        ('Civilian','Civil',4,1,2,malla[::4]),('Raiders','Bandido solitario',5,1,1,malla[1::4]),
        ('Raiders','Banda organizada',4,2,3,malla[2::4]),('Mercenaries','Mercenario',2,2,2,malla[3::4]),
        ('West','Militar',3,2,3,bases[::2]),('East','Militar',2,2,3,bases[1::2]),
        (SNIPER_ROLE,'Francotirador',2,1,1,[[6508,3161],[8490,2832],[9396,8118],[4862,7318]])]:
        r=fila(fac,n)
        r.update(ia19.modelo(rol),puntos=[list(p) for p in puntos],min=lo,max=hi,prob=100,
                 ruta='ROAMING' if fac in ('Civilian','Raiders',SNIPER_ROLE) else 'ROAMING_LOCAL',
                 desde=400,hasta=1400,retirada=1800)
        if fac==SNIPER_ROLE: r.update(desde=750,hasta=1700,retirada=2100)
        acudir(r,600)
        rows.append(r)
    return rows


LIBRE = 'A medida'
SNIPER_ROLE='Sniper Patrol'
SNIPER_LOADOUT='MongeSniperPatrolLoadout'
FACCIONES = {'Civilian':('Civiles','SurvivorLoadout'), 'Raiders':('Bandidos','BanditLoadout'),
             'West':('Militares','WestLoadout'), 'East':('Este','EastLoadout'),
             'Guards':('Guardias','PoliceLoadout'), 'Mercenaries':('Mercenarios','WestLoadout'),
             SNIPER_ROLE:('Francotirador',SNIPER_LOADOUT)}
ROL_BASE = {'Civilian':'Civil', 'Raiders':'Bandido solitario', 'West':'Militar', 'East':'Militar',
            'Guards':'Guardia', 'Mercenaries':'Mercenario', SNIPER_ROLE:'Francotirador'}
KITS = sorted({v[1] for v in FACCIONES.values()} | {interior.KIT})
RUTAS = {'ROAMING':'Errante','ROAMING_LOCAL':'Recorrido local'}
LIMITES = {'grupos':(1,100),'min':(1,20),'max':(1,20),'prob':(1,100),'precisionMin':(0,100),
           'precisionMax':(0,100),'desde':(1,20000),'hasta':(2,30000),'retirada':(3,40000),
           'reaparicion':(1,86400),'espera':(1,86400)}
ETIQUETAS = ['Patrullas simultáneas','IA mín. por patrulla','IA máx. por patrulla','Probabilidad (%)',
             'Puntería mín. (0–100)','Puntería máx. (0–100)','Activar desde (m)','Activar hasta (m)',
             'Retirada (m)','Reaparición (s)','Espera de retirada (s)']
FORMATO = 'MongeCo-op/1.4'


def exigir(ok,msg):
    if not ok:
        raise ValueError(msg)


def fila(fac,grupos=1):
    local = fac in ('West','East')
    precisionMin,precisionMax=ia19.ROLES[ROL_BASE[fac]][:2]
    row=dict(faccion=fac,kit=FACCIONES[fac][1],ruta='ROAMING_LOCAL' if local else 'ROAMING',
                saqueo='DEFAULT' if local else 'ALL',grupos=grupos,min=1,max=2 if fac=='Civilian' else 3,
                prob=80,precisionMin=precisionMin,precisionMax=precisionMax,desde=350,hasta=2000,retirada=3000,
                reaparicion=RAPIDO,espera=RAPIDO)
    if fac==SNIPER_ROLE:
        row.update(min=1,max=1,prob=40,saqueo='DEFAULT',reaparicion=180)
    return row


def filas(level,ia=None,mapa=None):
    terreno=mapas.terreno(mapa)
    if level in (DENSA,SWAROG): mapa,terreno=mapas.LIVONIA,mapas.terreno(mapas.LIVONIA)
    if level==LATENTE:
        exigir(terreno.nombre==mapas.CHERNARUS,'Amenaza latente requiere Chernarus.')
        exigir(ia is None,'Selecciona A medida para modificar las patrullas.')
        return filas(LIBRE,interior.filas(fila,terreno.catalogo),mapa)
    if level in GUERRAS:
        exigir(ia is None,'Selecciona A medida para modificar las patrullas.')
        return filas(LIBRE,perimetro(level),mapa)
    if level in (ia19.VIVO,ACTIVO,DENSA):
        exigir(ia is None,'Selecciona A medida para modificar las patrullas.')
        return filas(LIBRE,densa() if level==DENSA else activo() if level==ACTIVO else ia19.vivo(fila),mapa)
    if level in LEVELS:
        exigir(ia is None,'Selecciona A medida para modificar las patrullas.')
        return [fila(f,g) for f,g in zip(('Civilian','Raiders','West'),LEVELS[level])]
    exigir(level==LIBRE and isinstance(ia,list) and len(ia)<=100,'Perfil de IA incorrecto (máximo 100 filas).')
    for i,r in enumerate(ia,1):
        err='Patrulla '+str(i)+' · '
        exigir(isinstance(r,dict) and set(r)-{'puntos','conducta','recargaInfectados'}==set(fila('Civilian')),err+'campos incorrectos.')
        exigir(type(r.get('recargaInfectados',False)) is bool,err+'la recarga contra infectados debe ser booleana.')
        exigir(r['faccion'] in FACCIONES and r['kit'] in KITS and r['ruta'] in RUTAS
               and r['saqueo'] in ia19.SAQUEO,err+'revisa facción, equipo, ruta y saqueo.')
        if r['faccion']==SNIPER_ROLE:
            exigir(r['kit']==SNIPER_LOADOUT and r['ruta']=='ROAMING' and r['min']==r['max']==1,
                   err+'Sniper Patrol requiere el equipo Scout, origen errante y un tirador por grupo.')
        else:
            exigir(r['kit']!=SNIPER_LOADOUT,err+'Equipo reservado a Sniper Patrol.')
        if 'puntos' in r:
            pts=r['puntos']
            exigir(isinstance(pts,list) and 1<=len(pts)<=200,err+'elige entre 1 y 200 orígenes manuales.')
            exigir(all(isinstance(pt,list) and len(pt)==2 and all(type(v) is int and 0<v<terreno.lado for v in pt) for pt in pts),err+'coordenadas X, Z fuera de '+terreno.nombre+'.')
            exigir(len({tuple(pt) for pt in pts})==len(pts),err+'hay puntos repetidos.')
        for (k,(lo,hi)),nombre in zip(LIMITES.items(),ETIQUETAS):
            exigir(type(r[k]) is int and lo<=r[k]<=hi,err+f'{nombre} debe estar entre {lo} y {hi}.')
        ia19.validar(r)
        exigir('puntos' not in r or len(r['puntos'])>=r['grupos'],err+'faltan puntos manuales para el límite de patrullas.')
        exigir(r['min']<=r['max'] and r['precisionMin']<=r['precisionMax'],err+'mínimo superior al máximo.')
        exigir(r['desde']<r['hasta']<r['retirada'],err+'ordena las tres distancias de menor a mayor.')
    bandos=[r.get('conducta',{}).get('bando','West') for r in ia if r['faccion']==SNIPER_ROLE]
    exigir(len(set(bandos))==len(bandos),'Usa una fila de tiradores por facción. Para más puestos aumenta los grupos.')
    exigir(sum(r['grupos'] for r in ia if r['ruta']=='ROAMING')<=200,'Máximo de 200 patrullas errantes en el panel.')
    exigir(sum(len(r.get('puntos',[])) for r in ia)<=2000,'Máximo de 2.000 orígenes por perfil.')
    return copy.deepcopy(ia)


def totales(rows):
    return len({r.get('conducta',{}).get('bando','West') if r['faccion']==SNIPER_ROLE else r['faccion'] for r in rows}),sum(r['grupos'] for r in rows),sum(r['grupos']*r['max'] for r in rows)


def resumen(rows):
    return '%d facciones · hasta %d patrullas y %d IA'%totales(rows)


def validar_reloj(diurno, horaInicio):
    exigir(type(diurno) is bool,'El ajuste de hora fija debe ser booleano.')
    exigir(type(horaInicio) is int and 0<=horaInicio<=23,'Elige una hora de inicio entera entre 0 y 23.')


def validar(datos):
    d=copy.deepcopy(datos)
    claves={'level','gear','day','night','rain','close','custom'}
    exigir(isinstance(d,dict) and set(d)-{'ia','jugadores','vision','inicio','diurno','horaInicio','botin','iman','mapa','atajos'}==claves,'Se esperaba una configuración completa de MongeCo-op.')
    exigir(type(d.get('botin',True)) is bool,'El botín debe ser booleano.')
    exigir(type(d.get('atajos',True)) is bool,'Los atajos deben ser booleanos.')
    if d['level']==LATENTE: d.setdefault('iman',False)
    exigir(type(d.get('iman',True)) is bool,'Las zonas imán deben ser booleanas.')
    mapa=mapas.terreno(d.get('mapa')).nombre
    if mapa==mapas.CHERNARUS: d.pop('mapa',None)
    exigir(d['level']==LIBRE or d['level'] in POR_MAPA[mapa],'El perfil de patrullas no corresponde a '+mapa+'.')
    validar_reloj(d.get('diurno',True),d.get('horaInicio',9))
    if 'inicio' in d:
        inicio.validar(d['inicio'],mapa)
        exigir(d['close'] is False,'El inicio conjunto es incompatible con Cercana.')
    if 'vision' in d: ia19.validar_noche(d['vision'])
    jugadores.validar(d.get('jugadores',{}))
    filas(d['level'],d.get('ia'),mapa)
    exigir(isinstance(d['custom'],dict) and all(isinstance(v,str) for v in d['custom'].values()),'Equipo personalizado incorrecto.')
    exigir(d['gear'] in list(equipo.SETS)+[equipo.CUSTOM],'Equipo desconocido.')
    if d['custom'] or d['gear']==equipo.CUSTOM:
        equipo.preset(d['custom'])
    for k in ('rain','close'):
        exigir(type(d[k]) is bool,'Las casillas deben ser booleanas.')
    for k in ('day','night'):
        try:
            n=float(str(d[k]).replace(',','.'))
        except ValueError:
            raise ValueError('Usa multiplicadores numéricos.')
        exigir(.1<=n<=64,'Multiplicadores admitidos de 0,1 a 64.')
        d[k]=str(n)
    return d


def importar(path):
    p=Path(path)
    exigir(p.suffix.lower()=='.json' and p.stat().st_size<=512000,'Selecciona un JSON de hasta 500 KiB.')
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    if isinstance(d,dict) and 'formato' in d:
        exigir(set(d)=={'formato','partida'} and d['formato'] in (FORMATO,'MongeCo-op/1.5','MongeCo-op/1.7','MongeCo-op/1.8','MongeCo-op/1.9','MongeCo-op/1.10','MongeCo-op/1.11','MongeCo-op/1.12','MongeCo-op/1.13','MongeCo-op/1.14','MongeCo-op/1.17','MongeCo-op/1.18','MongeCo-op/1.20','MongeCo-op/1.21'),'Versión de perfil no compatible.')
        d=d['partida']
    return validar(d)


def exportar(path,datos):
    p=Path(path)
    exigir(p.suffix.lower()=='.json' and p.name.lower() not in ('rutas.json','ajustes.json','plantilla.json',
           'aipatrolsettings.json','cfggameplay.json','mongeequipo.json'),'Elige un nombre de perfil independiente.')
    d=validar(datos)
    if d['gear']!=equipo.CUSTOM:
        d['custom']={}
    version='MongeCo-op/1.5' if any('puntos' in r for r in d.get('ia') or []) else FORMATO
    if d.get('jugadores'): version='MongeCo-op/1.7'
    if any(r['faccion']==SNIPER_ROLE for r in d.get('ia') or []) or any(v['gear']==jugadores.CLAUX for v in d.get('jugadores',{}).values()): version='MongeCo-op/1.8'
    if d['level']==ia19.VIVO or 'vision' in d or any('conducta' in r or r['saqueo'] not in ('DEFAULT','ALL') for r in d.get('ia',[])):
        version='MongeCo-op/1.9'
    if 'inicio' in d or d['level']==ACTIVO: version='MongeCo-op/1.10'
    if 'diurno' in d or d['level'] in GUERRA: version='MongeCo-op/1.11'
    if 'botin' in d or {'anterior','volver'} & d.get('inicio',{}).keys(): version='MongeCo-op/1.12'
    if 'mapa' in d or 'iman' in d: version='MongeCo-op/1.13'
    if 'atajos' in d or any(v['gear']==jugadores.CQC for v in d.get('jugadores',{}).values()):
        version='MongeCo-op/1.14'
    if any(v['gear']==jugadores.CLAUX_AK for v in d.get('jugadores',{}).values()):
        version='MongeCo-op/1.18'
    if 'horaInicio' in d or d['level']==LATENTE or any('recargaInfectados' in r or r['kit']==interior.KIT for r in d.get('ia') or []):
        version='MongeCo-op/1.20'
    if any(v['gear']==jugadores.SURVIVAL_HUNTER for v in d.get('jugadores',{}).values()):
        version='MongeCo-op/1.21'
    value=json.dumps(dict(formato=version,partida=d),ensure_ascii=False,indent=2)
    exigir(len(value.encode('utf8'))<=512000,'Perfil demasiado grande.')
    with p.open('x',encoding='utf8') as f:
        f.write(value)


def diferencias(a,b):
    def plano(d):
        d=validar(d)
        out=dict(Perfil=d['level'],Día=d['day'],Noche=d['night'],Lluvia=d['rain'],
                 Cercanía=d['close'],Equipo=d['gear'])
        out['Mapa']=d.get('mapa',mapas.CHERNARUS)
        out['Atajos al nacer']=d.get('atajos',True)
        out['Zonas imán']=d.get('iman',True)
        out['Botín IA']=d.get('botin',True)
        out['Reloj al arrancar']=f"{d.get('horaInicio',9):02d}:00" if d.get('diurno',True) else 'Persistente'
        if 'inicio' in d:
            for k,v in d['inicio'].items(): out['Inicio · '+k]=v
        if d['gear']==equipo.CUSTOM:
            out.update({equipo.SLOTS[k]:v for k,v in d['custom'].items()})
        out['Visión nocturna global']=str(d.get('vision','Original'))
        for plaza,kit in d.get('jugadores',{}).items():
            out['Equipo · '+plaza]=kit['gear']+' '+json.dumps(kit['custom'],sort_keys=True,ensure_ascii=False)
        for i,r in enumerate(filas(d['level'],d.get('ia'),d.get('mapa')),1):
            for clave,valor in r.get('conducta',{}).items():
                out[f'Grupo {i} · '+ia19.ETIQUETAS[clave]]=valor
            out[f'Grupo {i} · orígenes X/Z']=str(r.get('puntos','Automáticos'))
            out[f'Grupo {i} · recarga contra infectados']=r.get('recargaInfectados',False)
            for k,nombre in zip(['faccion','kit','ruta','saqueo']+list(LIMITES),['Facción','Equipo','Ruta','Saqueo']+ETIQUETAS):
                out[f'Grupo {i} · {nombre}']=r[k]
        return out
    x,y=plano(a),plano(b)
    return '\n'.join(f"{k}    {x.get(k,'—')}  →  {y.get(k,'—')}" for k in dict.fromkeys([*x,*y])
                     if x.get(k)!=y.get(k)) or 'Sin diferencias de juego.'


def patrullas(obj,level,ia=None,vista=False,botin=True,mapa=None):
    obj=copy.deepcopy(obj)
    exigir(obj.get('m_Version')==32,'Se esperaba AIPatrolSettings v32. Revisa la versión de Expansion.')
    rows=filas(level,ia,mapa)
    pools=obj['Patrols']
    origenes={
        'ROAMING':[p for p in pools if p.get('Behaviour')=='ROAMING' and p.get('Waypoints')
                   and not p.get('ObjectClassName') and p.get('LoadBalancingCategory')=='Survivor'],
        'ROAMING_LOCAL':[p for p in pools if p.get('Behaviour')=='ROAMING_LOCAL'
                   and (p.get('ObjectClassName') or '').startswith('Land_Mil_')
                   and p.get('LoadBalancingCategory')=='MilitaryRoaming']}
    def tope(n):
        return [dict(MinPlayers=0,MaxPlayers=255,MaxPatrols=n)]
    caps={'Global':tope(totales(rows)[1])}
    result=[]
    for ruta,origen in origenes.items():
        subset=[(i,r) for i,r in enumerate(rows,1) if r['ruta']==ruta and r['faccion']!=SNIPER_ROLE]
        if not subset:
            continue
        # Cada origen errante aloja una patrulla. Un tipo de edificio tiene múltiples instancias.
        cupos=[r['grupos'] if ruta=='ROAMING' else 1 for i,r in subset]
        if sum(cupos)>len(origen):
            cupos=[0 if 'puntos' in r else n for n,(i,r) in zip(cupos,subset)]
        exigir(vista or sum(cupos)<=len(origen),f'{RUTAS[ruta]} · se necesitan {sum(cupos)} orígenes y la plantilla contiene {len(origen)}. Reduce patrullas o filas.')
        indices=list(range(len(subset)))
        if any('conducta' in r for _,r in subset):
            cupos=[0 if 'puntos' in r else n for n,(_,r) in zip(cupos,subset)]
            indices=[i for i,n in enumerate(cupos) if n]
        for _ in range(len(origen)-sum(cupos) if indices else 0):
            idx=min(indices,key=lambda j:cupos[j]/subset[j][1]['grupos'])
            cupos[idx]+=1
        origen=origen[::2]+origen[1::2]
        for (i,r),n in zip(subset,cupos):
            fac=r['faccion']
            cat=FACCIONES[fac][0]+('_'+str(i) if level not in LEVELS else '')
            caps[cat]=tope(r['grupos'])
            bases=origen[:n]
            if 'puntos' in r:
                exigir(origenes['ROAMING'],'Falta una plantilla base Survivor para orígenes manuales.')
                modelo=origenes['ROAMING'][0]
                cadenas=isinstance(modelo['Waypoints'][0],str)
                bases=[dict(modelo,ObjectClassName='',UseRandomWaypointAsStartPoint=0,MinSpreadRadius=0,
                            MaxSpreadRadius=0,Waypoints=[f'{x} 0 {z}' if cadenas else [x,0,z]])
                       for x,z in r['puntos']]
            for num,base in enumerate(bases,1):
                p=copy.deepcopy(base)
                p.update(Name=cat+'_'+str(num),Faction=fac,Loadout=r['kit'],Behaviour=ruta,
                         LoadBalancingCategory=cat,NumberOfAI=r['min'],NumberOfAIMax=r['max'],
                         AccuracyMin=r['precisionMin']/100,AccuracyMax=r['precisionMax']/100,
                         Chance=r['prob']/100,MinDistRadius=r['desde'],MaxDistRadius=r['hasta'],
                         DespawnRadius=r['retirada'],RespawnTime=r['reaparicion'],DespawnTime=r['espera'],
                         Persist=0,CanBeTriggeredByAI=0,UnlimitedReload=4 if r.get('recargaInfectados') else 0,LootingBehaviour=r['saqueo'],
                         EnableFlankingOutsideCombat=1)
                ia19.aplicar(p,r)
                result.append(p)
            origen=origen[n:]
    snipers=[(i,r) for i,r in enumerate(rows,1) if r['faccion']==SNIPER_ROLE]
    for indice,r in snipers:
        exigir(origenes['ROAMING'],'Falta una plantilla Survivor para los tiradores.')
        points=[]
        if 'puntos' in r:
            points=[(x,0,z) for x,z in r['puntos']]
        else:
            for base in origenes['ROAMING']:
                for point in base['Waypoints']:
                    if isinstance(point,str):
                        point=point.strip('<> ').replace(',',' ').split()
                    exigir(len(point)==3,'Coordenada de francotirador incompleta.')
                    value=tuple(map(float,point))
                    if value not in points: points.append(value)
        exigir(points,'No hay posiciones disponibles para Sniper Patrol.')
        cadenas=isinstance(origenes['ROAMING'][0]['Waypoints'][0],str)
        cat=SNIPER_ROLE if len(snipers)==1 else 'Tiradores_'+str(indice)
        caps[cat]=tope(r['grupos'])
        for num in range(1,r['grupos']+1):
            candidatos=points[num-1::r['grupos']] if 'puntos' in r else points
            if vista and not candidatos: candidatos=points
            p=copy.deepcopy(origenes['ROAMING'][0])
            p.update(Name=cat+'_'+str(num),Faction='West',Loadout=r['kit'],Behaviour='HALT',
                     LoadBalancingCategory=cat,NumberOfAI=1,NumberOfAIMax=1,
                     Speed='STATIC',UnderThreatSpeed='SPRINT',AccuracyMin=r['precisionMin']/100,
                     AccuracyMax=r['precisionMax']/100,DefaultStance='PRONE',
                     SniperProneDistanceThreshold=150,Chance=r['prob']/100,
                     MinDistRadius=r['desde'],MaxDistRadius=r['hasta'],DespawnRadius=r['retirada'],
                     RespawnTime=r['reaparicion'],DespawnTime=r['espera'],Persist=0,
                     CanBeTriggeredByAI=0,UnlimitedReload=4 if r.get('recargaInfectados') else 0,LootingBehaviour=r['saqueo'],
                     ObjectClassName='',UseRandomWaypointAsStartPoint=1,
                     MinSpreadRadius=0,MaxSpreadRadius=0,
                     Waypoints=[' '.join(map(str,pt)) if cadenas else list(pt) for pt in candidatos])
            ia19.aplicar(p,r)
            result.append(p)
    for p in result:
        # El prefijo activa en la misión los relevos, las zonas imán y los suministros.
        p['Name']='Monge113_'+p['Name']
        if botin: p['CanBeLooted']=1
    obj.update(Enabled=int(bool(rows)),Patrols=result,LoadBalancingCategories=caps)
    return obj
