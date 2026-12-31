"""MongeCo-op • instalación local para una biblioteca de Steam personal."""
import tempfile
import equipo
import inicio as nacimientos
import mapas
import interior
import servermod
from jugadores import VERSION
import os, json, shutil, subprocess, re, secrets, copy
from pathlib import Path
from datetime import datetime
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parent
MODS = {'1559212036':'CF','2545327648':'Dabs Framework','2291785308':'DayZ-Expansion-Core','2792982069':'DayZ-Expansion-AI'}
from perfiles import LEVELS, SNIPER_LOADOUT, patrullas as patrols, validar, validar_reloj
EXE = 'DayZServer_x64.exe'
IMAN_POR_DEFECTO=object()
def check(ok,why):
    if not ok: raise ValueError(why)
def write(path,data):
    temp=path.with_suffix(path.suffix+'.nuevo')
    temp.write_bytes(data if isinstance(data,bytes) else data.encode('utf-8'))
    temp.replace(path)
def dump(path,obj): write(path,json.dumps(obj,indent=2,ensure_ascii=False))
def read(path): return json.loads(path.read_text(encoding='utf-8-sig'))
def detect():
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as key:
        root=Path(winreg.QueryValueEx(key,'SteamPath')[0])
    libs=[root]
    vdf=root/'steamapps/libraryfolders.vdf'
    if vdf.exists():
        libs.extend(Path(x.replace('\\\\','\\')) for x in re.findall(r'"path"\s+"([^"]+)"',vdf.read_text(encoding='utf8')))
    def find(rel,target):
        return next((str(p/'steamapps'/rel) for p in libs if (p/'steamapps'/rel/target).exists()),'')
    return find('common/DayZServer',EXE),find('workshop/content/221100',next(iter(MODS)))
def stopped():
    cmd=Path(os.environ['SystemRoot'])/'System32/tasklist.exe'
    out=subprocess.check_output([str(cmd),'/FI','IMAGENAME eq '+EXE,'/FO','CSV'],creationflags=subprocess.CREATE_NO_WINDOW)
    check(EXE.lower().encode() not in out.lower(),'Hay un servidor DayZ activo. Ciérralo antes de cambiar archivos o hacer copias.')
def xml(x): return ET.tostring(x,encoding='utf-8')
def world(src,close,rain):
    sp='cfgplayerspawnpoints.xml'
    wx='cfgweather.xml'
    data={n:(src/n).read_bytes() for n in (sp,wx)}
    return ajustar_mundo(data,close,rain)

def ajustar_mundo(data,close,rain):
    sp,wx="cfgplayerspawnpoints.xml","cfgweather.xml"
    if close:
        root=ET.fromstring(data[sp])
        fresh=root.find('fresh')
        for tag,val in [('group_params/enablegroups','true'),('group_params/lifetime','300'),('group_params/counter','1'),('spawn_params/min_dist_player','50'),('spawn_params/max_dist_player','150'),('generator_params/grid_width','130'),('generator_params/grid_height','130'),('generator_params/grid_density','7')]:
            fresh.find(tag).text=val
        groups=fresh.findall('generator_posbubbles/group')
        check(len(groups)>1,'Formato de grupos desconocido.')
        for group in groups:
            pts=group.findall('pos')
            check(pts,'Grupo sin punto inicial.')
            for pt in pts[1:]: group.remove(pt)
        data[sp]=xml(root)
    if rain:
        root=ET.fromstring(data[wx])
        root.set('enable','1')
        root.find('rain/thresholds').set('min','0.75')
        root.find('rain/limits').set('max','0.8')
        data[wx]=xml(root)
    return data

MANANA=mapas.terreno().manana


def hora_servidor(manana, diurno, horaInicio):
    validar_reloj(diurno,horaInicio)
    return f"{manana.rsplit('/',2)[0]}/{horaInicio:02d}/00" if diurno else 'SystemTime'


def ajustar_partida(cfg,obj,day,night,gear,custom,existente=False,gestionado=False,diurno=True,manana=MANANA,horaInicio=9):
    player=obj['PlayerData']
    file='MongeEquipo.json'
    check(not player.get('spawnGearPresetFiles') or player['spawnGearPresetFiles']==[file],
          'Hay equipo inicial ajeno al panel. Revisa cfggameplay.json.')
    check(gear in equipo.SETS or gear==equipo.CUSTOM,'Elige un equipo válido.')
    for name,value in [('serverTimeAcceleration',day),('serverNightTimeAcceleration',night)]:
        v=float(str(value).replace(',','.'))
        check(.1<=v<=64,'Cada multiplicador debe estar entre 0,1 y 64.')
        pattern=r'(?mi)^[ \t]*'+name+r'\s*=\s*[^;\n]+;'
        cfg,n=re.subn(pattern,name+' = '+str(v)+';',cfg)
        check(n==1,'Revisa el ajuste único de '+name)
    hora=hora_servidor(manana,diurno,horaInicio)
    for name,value in [('serverTime','"'+hora+'"'),('serverTimePersistent',str(int(not diurno)))]:
        patron=r'(?mi)^[ \t]*'+name+r'[ \t]*=[ \t]*[^;\r\n]+;'
        cfg,n=re.subn(patron,name+' = '+value+';',cfg)
        check(n==1,'Revisa el ajuste único de '+name)
    active=gear!=equipo.VANILLA
    flag='enableCfgGameplayFile'
    pattern=r'(?mi)^[ \t]*'+flag+r'\s*=\s*[01]\s*;'
    setting=flag+' = '+str(int(active))+';'
    if re.search(pattern,cfg):
        check(not re.search(r'(?mi)^\s*enableCfgGameplayFile\s*=\s*1\s*;',cfg)
              or player.get('spawnGearPresetFiles')==[file],
              'cfgGameplay está activado manualmente. Revisa la configuración antes de aplicar.')
        cfg,n=re.subn(pattern,setting,cfg)
        check(n==1,'Hay varias opciones de cfgGameplay.')
    else:
        check(flag.lower() not in cfg.lower(),'Revisa enableCfgGameplayFile.')
        cfg=setting+'\n'+cfg
    updates={'serverDZ.cfg':cfg}
    if active:
        check(not existente or player.get('spawnGearPresetFiles')==[file]
              or gestionado,'Ya existe MongeEquipo.json. Revisa la misión.')
        fields=custom if gear==equipo.CUSTOM else equipo.SETS[gear]
        updates[file]=equipo.preset(fields)
        player['spawnGearPresetFiles']=[file]
    else:
        player.pop('spawnGearPresetFiles',None)
    updates['cfggameplay.json']=obj
    return updates

def contains_class(value,name):
    if isinstance(value,dict):
        return value.get('ClassName')==name or any(contains_class(v,name) for v in value.values())
    if isinstance(value,list):
        return any(contains_class(v,name) for v in value)
    return False

def sniper_loadout(west):
    choices=[entry for entry in west.get('Sets',[])
             if entry.get('ClassName')=='WEAPON' and contains_class(entry,'Scout')]
    check(len(choices)==1,'WestLoadout debe contener exactamente una opción Scout para crear Sniper Patrol.')
    check(contains_class(choices[0],'Mag_Scout_5Rnd'),
          'La opción Scout de WestLoadout no contiene Mag_Scout_5Rnd.')
    result=copy.deepcopy(west)
    result['Sets']=[copy.deepcopy(choices[0])]
    return result

class Server:
    def __init__(self,server,mods,mapa=None):
        self.terreno=t=mapas.terreno(mapa)
        check(server and mods,'Selecciona las carpetas del servidor y Workshop.')
        self.s=Path(server).resolve()
        self.mods=[Path(mods).resolve()/i for i in MODS]
        self.src=self.s/('mpmissions/dayzOffline.'+t.mision)
        self.m=self.s/('mpmissions/MongeCo-op.'+t.mision)
        self.d=self.s/t.carpeta
        self.cfg=self.d/'serverDZ.cfg'
        self.profile=self.d/'Perfil'
        self.ai=self.m/'expansion/settings/AIPatrolSettings.json'
        self.original=self.d/'plantilla.json'
        self.copies=self.s/(t.carpeta+'-Copias')
    def versiones(self):
        versiones={}
        for p in self.mods:
            meta=p/'mod.cpp'
            v=None
            if meta.is_file():
                v=re.search(r'(?im)^\s*version\s*=\s*"?([0-9]+(?:\.[0-9]+)+)',meta.read_text('utf-8-sig',errors='replace'))
            versiones[MODS[p.name]]=v[1] if v else 'sin versión declarada'
        return versiones

    def diagnostico(self):
        filas=['MODS EN ORDEN DE CARGA · versiones declaradas en mod.cpp']
        versiones=self.versiones()
        for p in self.mods:
            nombre=MODS[p.name]
            filas.append(f"{nombre} · {versiones[nombre]} · {len(list((p/'addons').glob('*.pbo')))} PBO")
        filas.extend(['','CONFIGURACIÓN'])
        for p,v in [(self.ai,32),(self.profile/'ExpansionMod/Settings/AISettings.json',20)]:
            if p.exists():
                n=read(p).get('m_Version')
                filas.append(f'{p.name} · v{n}'+(' · revisar compatibilidad' if n!=v else ''))
            else:
                filas.append(p.name+' · pendiente de generación o ausente')
        filas.append('La presencia de archivos no confirma la carga. Comprueba el RPT de la sesión.')
        return '\n'.join(filas)

    def validate(self):
        check((self.s/EXE).is_file() and (self.src/'init.c').is_file(),'Selecciona DayZServer con la misión oficial de '+self.terreno.nombre+' ('+self.src.name+').')
        keys={}
        for p in self.mods:
            check(';' not in str(p) and any((p/'addons').glob('*.pbo')),'Falta '+MODS[p.name]+' en '+str(p))
            files=list((p/'keys').glob('*.bikey'))
            check(files,'Faltan claves de '+MODS[p.name])
            for f in files:
                data=f.read_bytes()
                check(keys.get(f.name,data)==data,'Claves de Workshop distintas. Actualiza los mods.')
                keys[f.name]=data
        for name,data in keys.items():
            dest=self.s/'keys'/name
            check(not dest.exists() or dest.read_bytes()==data,'Clave ya existente distinta. Revisa antes de cambiarla: '+name)
        return keys
    def owned(self):
        check((self.d/'MongeCo-op.id').is_file() and self.m.is_dir() and self.cfg.is_file(),'Primero prepara la misión de '+self.terreno.nombre+'.')
    def prepare(self,pw,close,rain,diurno=True,horaInicio=9):
        stopped()
        hora=hora_servidor(self.terreno.manana,diurno,horaInicio)
        keys=self.validate()
        check(not self.m.exists() and not self.d.exists(),'MongeCo-op ya existe en '+self.terreno.nombre+'. Para modificarlo usa Aplicar.')
        check(re.fullmatch('[a-zA-Z0-9_-]{12,48}',pw),'Usa de 12 a 48 letras sin tildes, números, guion o guion bajo.')
        data=world(self.src,False,False)
        check(not any((self.src/x).exists() for x in ('expansion','ExpansionMod')),'Usa una misión base limpia, sin configuraciones previas de Expansion.')
        check((self.src/'cfggameplay.json').is_file(),'Falta cfggameplay.json en la misión oficial.')
        read(self.src/'cfggameplay.json')['PlayerData']
        with tempfile.TemporaryDirectory(dir=self.s) as folder:
            stage=Path(folder)
            d=stage/self.d.name
            mission=stage/self.m.name
            (d/'Perfil').mkdir(parents=True)
            shutil.copytree(self.src,mission,ignore=shutil.ignore_patterns('storage*','*.log','*.RPT','*.ADM','*.bak'))
            for name,val in data.items(): write(mission/name,val)
            write(d/self.cfg.name,'''hostname = "%s";
password = "%s";
passwordAdmin = "%s";
maxPlayers = 5;
verifySignatures = 2;
forceSameBuild = 1;
steamQueryPort = 27016;
instanceId = 1;
storageAutoFix = 1;
serverTime = "%s";
serverTimeAcceleration = 4;
serverNightTimeAcceleration = 2;
serverTimePersistent = %d;
logAverageFps = 30;
logMemory = 30;
class Missions {
    class DayZ {
        template = "%s";
    };
};
'''%(self.terreno.carpeta,pw,secrets.token_hex(12),hora,int(not diurno),self.m.name))
            ajustes=dict(level=interior.NIVEL,close=close,rain=rain,day=4,night=2,gear=equipo.VANILLA,custom={})
            if not diurno: ajustes['diurno']=False
            if horaInicio!=9: ajustes['horaInicio']=horaInicio
            if self.terreno.nombre!=mapas.CHERNARUS:
                from perfiles import DENSA
                ajustes.update(mapa=self.terreno.nombre,level=DENSA)
            else:
                ajustes['iman']=False
            # Las cuentas ya introducidas en el otro mapa se reutilizan sin salir del anfitrión.
            for otro in mapas.MAPAS.values():
                cuentas=self.s/otro.carpeta/'identidades.json'
                if cuentas.is_file() and not (d/'identidades.json').exists():
                    shutil.copyfile(cuentas,d/'identidades.json')
            dump(d/'ajustes.json',ajustes)
            write(d/'MongeCo-op.id','1')
            stopped()
            (self.s/'keys').mkdir(exist_ok=True)
            for name,val in keys.items():
                if not (self.s/'keys'/name).exists(): write(self.s/'keys'/name,val)
            mission.rename(self.m)
            try: d.rename(self.d)
            except Exception:
                self.m.rename(mission)
                raise
        return 'Misión creada. Arranca una vez y espera a que Expansion genere la plantilla.'
    def almacenamiento(self):
        stopped()
        self.owned()
        destino=self.m/'storage_1'
        check(destino.is_dir(),'No se encuentra storage_1. No hay una partida estándar que retirar.')
        def directo(p):
            check(not p.is_symlink() and not getattr(p.lstat(),'st_file_attributes',0)&1024,
                  'Hay un enlace o unión. Revisa la ruta antes de continuar: '+str(p))
        directo(self.m.parent)
        if self.copies.exists(): directo(self.copies)
        for raiz in (self.m,self.d):
            directo(raiz)
            for ruta,dirs,files in os.walk(str(raiz),onerror=lambda err:check(False,str(err))):
                for name in dirs+files: directo(Path(ruta)/name)
        cfg=self.cfg.read_text('utf-8-sig')
        check((self.d/'MongeCo-op.id').read_text('utf8').strip()=='1' and
              re.findall(r'(?im)^\s*instanceId\s*=\s*([^;]+);',cfg)==['1'] and
              re.findall(r'(?im)^\s*template\s*=\s*"([^"]+)"',cfg)==[self.m.name] and
              not re.search(r'(?i)storagePath|storageFolder',cfg),
              'Configuración de persistencia distinta de la estándar. Operación cancelada.')
        return destino

    def nueva_partida(self,copia=None):
        origen=self.almacenamiento()
        if copia is None:
            copia=Path(self.backup())
        check(copia.parent==self.copies and not (copia/'storage_1-original').exists(),'Copia no válida para retirar la partida.')
        duplicado=copia/self.m.name/origen.name
        def inventario(root):
            return {p.relative_to(root):p.stat().st_size for p in root.rglob('*') if p.is_file()}
        check((copia/'completa').is_file() and duplicado.is_dir() and
              inventario(origen)==inventario(duplicado),'Copia sin verificar. Se mantiene la partida.')
        self.almacenamiento()
        stopped()
        marca=self.profile/nacimientos.MARCA
        check(not marca.exists(),'Inicio conjunto ya pendiente. Revisa la partida antes de continuar.')
        origen.rename(copia/'storage_1-original')
        try:
            punto=self.profile/nacimientos.ORIGEN
            if punto.exists():
                punto.rename(copia/'origen-anterior.json')
            if self.settings().get('inicio'):
                marca.touch(exist_ok=False)
        except Exception:
            if (copia/'origen-anterior.json').exists():
                (copia/'origen-anterior.json').rename(punto)
            (copia/'storage_1-original').rename(origen)
            raise
        return copia

    def backup(self):
        stopped()
        self.owned()
        stamp=datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        dest=self.copies/stamp
        dest.mkdir(parents=True)
        for p in (self.m,self.d): shutil.copytree(p,dest/p.name)
        write(dest/'completa','1')
        return str(dest)
    def mision_pendiente(self):
        control=self.d/'equipo-mision.json'
        datos=self.settings()
        patrullas=read(self.ai).get('Patrols')
        necesita=datos.get('atajos',True) or datos.get('jugadores') or datos.get('inicio') or patrullas
        return bool(necesita and (not control.exists() or 'botin' not in read(control)
                    or read(control).get('version')!=VERSION))

    def reloj_coincide(self,diurno,horaInicio=9):
        cfg=self.cfg.read_text('utf-8-sig')
        hora=hora_servidor(self.terreno.manana,diurno,horaInicio)
        return (re.findall(r'(?mi)^\s*serverTime\s*=\s*"([^"]+)"\s*;',cfg)==[hora]
                and re.findall(r'(?mi)^\s*serverTimePersistent\s*=\s*([01])\s*;',cfg)==[str(int(not diurno))])

    def settings(self):
        path=self.d/'ajustes.json'
        data=read(path) if path.exists() else ['Equilibrado',True,True]
        if isinstance(data,list):
            level,close,rain=data
            return dict(level=level,close=close,rain=rain,day=4,night=2,gear=equipo.VANILLA,custom={})
        return data

    def restore(self,folder):
        src=Path(folder).resolve()
        check(src.parent==self.copies.resolve() and (src/'completa').exists(),'Elige una copia completa de MongeCo-op-Copias.')
        for p in (self.m,self.d): check((src/p.name).is_dir(),'Copia incompleta.')
        check((src/self.d.name/'MongeCo-op.id').is_file() and (src/self.d.name/self.cfg.name).is_file()
              and (src/self.m.name/'init.c').is_file(),'Faltan archivos esenciales en la copia.')
        safe=Path(self.backup())
        pairs=[(p,p.with_name(p.name+'.restaurando'),safe/(p.name+'.anterior')) for p in (self.m,self.d)]
        for p,temp,old in pairs:
            check(not temp.exists(),'Revisa una restauración anterior en '+str(temp))
        moved=[]
        staged=[]
        try:
            for p,temp,old in pairs:
                staged.append(temp)
                shutil.copytree(src/p.name,temp)
            stopped()
            for p,temp,old in pairs:
                p.rename(old)
                moved.append((p,temp,old))
                temp.rename(p)
        except Exception:
            for p,temp,old in reversed(moved):
                if p.exists(): p.rename(temp)
                old.rename(p)
            raise
        finally:
            for temp in staged:
                if temp.exists(): shutil.rmtree(temp,ignore_errors=True)
        for p,temp,old in pairs:
            shutil.rmtree(old,ignore_errors=True)
        return 'Restaurada. Estado anterior guardado en '+str(safe)

    def gameplay(self,day,night,gear,custom,diurno=True,horaInicio=9):
        cfg=self.cfg.read_text(encoding='utf-8-sig')
        game=self.m/'cfggameplay.json'
        obj=read(game)
        files=ajustar_partida(cfg,obj,day,night,gear,custom,
                              (self.m/'MongeEquipo.json').exists(),self.original.exists(),diurno,self.terreno.manana,horaInicio)
        return {self.cfg if k=='serverDZ.cfg' else self.m/k:v for k,v in files.items()}

    def cuentas(self):
        p=self.d/'identidades.json'
        return read(p) if p.exists() else {}

    def apply(self,level,close,rain,day=4,night=2,gear=equipo.VANILLA,custom=None,ia=None,jugadores=None,cuentas=None,vision=None,inicio=None,diurno=True,botin=True,iman=IMAN_POR_DEFECTO,mapa=None,atajos=True,horaInicio=9):
        stopped()
        self.validate()
        self.owned()
        check(self.ai.exists(),'Falta la plantilla. Arranca una vez, espera al inicio de la misión y cierra el servidor.')
        check(mapas.terreno(mapa) is self.terreno,'El perfil pertenece a otro mapa. Selecciona '+(mapa or mapas.CHERNARUS)+' antes de aplicar.')
        data=world(self.src,close,rain)
        current=read(self.ai)
        template=read(self.original) if self.original.exists() else current
        check(current.get('m_Version')==template.get('m_Version'),'Expansion ha cambiado de versión. Revisa la plantilla antes de aplicar.')
        settings=dict(level=level,close=close,rain=rain,day=day,night=night,gear=gear,custom=custom or {})
        if ia is not None: settings['ia']=ia
        import jugadores as individual
        if botin is not True: settings['botin']=botin
        if atajos is not True: settings['atajos']=atajos
        if iman is not IMAN_POR_DEFECTO and (iman is not True or level==interior.NIVEL):
            settings['iman']=iman
        if mapa is not None: settings['mapa']=mapa
        if diurno is not True: settings['diurno']=diurno
        validar_reloj(diurno,horaInicio)
        if horaInicio!=9: settings['horaInicio']=horaInicio
        if inicio is not None: settings['inicio']=inicio
        if vision is not None: settings['vision']=vision
        if jugadores: settings['jugadores']=jugadores
        settings=validar(settings)
        if cuentas is None: cuentas=self.cuentas()
        individual.validar(jugadores or {},cuentas)
        result=patrols(template,level,ia,botin=botin,mapa=mapa)
        sniper_path=self.profile/'ExpansionMod/Loadouts'/(SNIPER_LOADOUT+'.json')
        sniper_data=None
        equipos_nuevos={}
        for kit in sorted({p['Loadout'] for p in result['Patrols']}):
            path=self.profile/'ExpansionMod/Loadouts'/(kit+'.json')
            if kit==interior.KIT:
                previsto=interior.equipo()
                if path.exists():
                    check(read(path)==previsto,'El equipo '+kit+' ha sido modificado. Conserva una copia y revisa el archivo antes de aplicar.')
                else:
                    equipos_nuevos[path]=previsto
            elif kit==SNIPER_LOADOUT:
                if sniper_path.exists():
                    sniper_data=read(sniper_path)
                else:
                    sniper_data=sniper_loadout(read(self.profile/'ExpansionMod/Loadouts/WestLoadout.json'))
                weapons=[entry for entry in sniper_data.get('Sets',[]) if entry.get('ClassName')=='WEAPON']
                check(len(weapons)==1 and contains_class(weapons[0],'Scout')
                      and contains_class(weapons[0],'Mag_Scout_5Rnd'),
                      'MongeSniperPatrolLoadout debe contener Scout y su cargador.')
            else:
                check(path.exists(),'Falta el equipamiento '+kit)
                check(read(path),'Equipamiento vacío '+kit)
        updates=self.gameplay(day,night,equipo.VANILLA if jugadores else gear,custom or {},diurno,horaInicio)
        updates.update(equipos_nuevos)
        if sniper_data is not None and not sniper_path.exists():
            updates[sniper_path]=sniper_data
        import conducta
        updates.update(conducta.cambios_noche(self,vision))
        updates.update(individual.cambios(self,jugadores or {},cuentas,settings,botin and bool(result['Patrols']),bool(result['Patrols'])))
        if cuentas or (self.d/'identidades.json').exists():
            updates[self.d/'identidades.json']=cuentas
        if not self.original.exists(): updates[self.original]=template
        updates.update({self.m/name:val for name,val in data.items()})
        updates[self.ai]=result
        updates[self.d/'ajustes.json']=settings
        marca=self.profile/nacimientos.MARCA
        punto=self.profile/nacimientos.ORIGEN
        if inicio and 'anterior' in inicio and (self.m/'storage_1').is_dir() and not marca.exists() and not punto.exists():
            x,z=self.terreno.catalogo[inicio['anterior']]['centro']
            updates[punto]=dict(X=x,Z=z,Anterior=True,Pendiente=True,Miembros=[])
        if not inicio and marca.is_file():
            updates[marca]=None
        previous={p:p.read_bytes() if p.exists() else None for p in updates}
        self.ultima_copia=Path(self.backup())
        stopped()
        done=[]
        try:
            for p,value in updates.items():
                if value is None: p.unlink()
                elif isinstance(value,dict): dump(p,value)
                else: write(p,value)
                done.append(p)
        except Exception:
            for p in reversed(done):
                if previous[p] is None: p.unlink()
                else: write(p,previous[p])
            raise
        return 'Perfil aplicado con copia previa. Ya puedes arrancar para jugar.'
    def start(self):
        stopped()
        self.owned()
        for name,data in self.validate().items():
            check((self.s/'keys'/name).is_file(),'Falta la clave '+name)
        # La lista permite que subprocess entrecomille cada argumento completo en Windows.
        cfg=self.cfg.resolve(strict=True)
        with cfg.open('rb') as f:
            check(f.read(1),'serverDZ.cfg está vacío. Revisa la copia antes de arrancar.')
        extra=servermod.instalar(BASE,self.d/'ServidorMod')
        args=[str(self.s/EXE), '-config='+str(cfg), '-profiles='+self.d.name+'/Perfil',
              '-port=2302', '-doLogs', '-adminLog', '-mod='+';'.join(map(str,self.mods)),
              '-serverMod='+str(extra)]
        return subprocess.Popen(args,cwd=self.s)
