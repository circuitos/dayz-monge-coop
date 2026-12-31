"""Histórico local por arranque del panel. Solo se guardan agregados."""
import re
import time
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
import motor
import perfiles as pf
import seguimiento


def carpeta(a):
    return a.s/(a.d.name+'-Informes')


def registros(a):
    for patron in ('*.RPT','ExpansionMod/Logs/ExpLog_*.log','script*.log','*.ADM'):
        for p in a.profile.glob(patron):
            if p.is_file():
                yield p, str(p.relative_to(a.profile))


def preparar(a):
    motor.stopped()
    a.owned()
    recuperar(a)
    d=a.settings()
    perfil='Primer inicio · sin perfil aplicado'
    if a.original.exists():
        _,n,b=pf.totales(pf.filas(d['level'],d.get('ia'),d.get('mapa')))
        perfil=f"{d['level']} · límites configurados de {n} patrullas y {b} IA"
    roles=[]
    if a.original.exists():
        for r in pf.filas(d['level'],d.get('ia'),d.get('mapa')):
            if 'conducta' in r:
                roles.append(pf.ia19.ver(r))
    previo={}
    for p,k in registros(a):
        s=p.stat()
        previo[k]=[s.st_size,s.st_ino]
    return dict(inicio=time.time(),perfil=perfil,roles=roles,previo=previo,ram=0)


def guardar(a,d):
    carpeta(a).mkdir(exist_ok=True)
    motor.dump(carpeta(a)/'pendiente.json',d)


def recuperar(a):
    p=carpeta(a)/'pendiente.json'
    if p.exists():
        motor.stopped()
        return finalizar(a,motor.read(p),None)


def resumen(a,d,codigo):
    edificios=0
    revisadas=con_reserva=propias=balas=sin_bolsa=0
    hallazgos=set()
    muestras=extras=con_acp=cartuchos=observaciones=vivos=cubiertos=techo=0
    excepciones={}
    error_motor=False
    suficientes=escasos=avisos=regresos=sin_puesto=relevos=atraidas=0
    fps=[]
    ram_rpt=0
    fallos=0
    leido=False
    picos={}
    eventos={'Spawning ':0,'Despawning ':0,'bots were wiped out':0}
    retiradas={'con IA':0,'con cero':0,'sin cantidad':0}
    tramos={}
    inicio_local=datetime.fromtimestamp(d['inicio'])
    segundos=inicio_local.hour*3600+inicio_local.minute*60+inicio_local.second
    duracion=int(time.time()-d['inicio'])
    ultima=None
    fuente=None
    errores=0
    for p,k in registros(a):
        rpt=p.suffix.lower()=='.rpt'
        try:
            s=p.stat()
            pos,creacion=d['previo'].get(k,[0,None])
            if s.st_size<pos or s.st_ino!=creacion:
                pos=0
            if s.st_size==pos or s.st_mtime<d['inicio']-1:
                continue
            with p.open('rb') as f:
                f.seek(pos)
                for raw in f:
                    line=raw.decode('utf8','ignore')
                    if rpt:
                        if '(F): Crashed' in line:
                            error_motor=True
                        leido=leido or ('Load existing setting file:' in line and 'AIPatrolSettings.json' in line)
                        if re.search(r'\(E\):|Can.t compile|Cannot open file|Failed to load',line,re.I):
                            fallos+=1
                        ram=re.search(r'Used memory:\s*(\d+)\s*KB',line,re.I)
                        if ram: ram_rpt=max(ram_rpt,int(ram[1]))
                        m=re.search(r'Average server FPS:\s*(\d+(?:[.,]\d+)?)',line,re.I)
                        if m:
                            fps.append(float(m[1].replace(',','.')))
                        continue
                    if p.name.lower().startswith('script'):
                        funcion=re.match(r"^\s*Function:\s*'(Monge[A-Za-z]+)'",line)
                        if funcion:
                            nombre=funcion[1]
                            excepciones[nombre]=excepciones.get(nombre,0)+1
                        if '[MongeTactica]' in line:
                            estados=re.search(r'Vivas (\d+) cubiertas (\d+) techo (\d+)',line)
                            if estados:
                                observaciones+=1
                                vivos+=int(estados[1])
                                cubiertos+=int(estados[2])
                                techo+=int(estados[3])
                        if '[MongeBotin]' in line:
                            recurso=re.search(r'\[MongeBotin\] Hallazgo (\w+)',line)
                            if recurso:
                                hallazgos.add(recurso[1])
                                continue
                            reparto=re.search(r'Extras (\d+) Cartuchos (\d+) Propia ([01])',line)
                            if reparto:
                                revisadas+=1
                                extras+=int(reparto[1])
                                con_reserva+=int(reparto[2])>0
                                propias+=int(reparto[3])
                                balas+=int(reparto[2])
                                continue
                            nuevo=re.search(r'Extras (\d+) ACP (\d+)',line)
                            if nuevo:
                                muestras+=1
                                extras+=int(nuevo[1])
                                con_acp+=int(nuevo[2])>0
                                cartuchos+=int(nuevo[2])
                                continue
                            carga=re.search(r'Casillas (\d+)/(\d+)',line)
                            if carga and int(carga[2])>0:
                                if 4*int(carga[1])>=int(carga[2]): suficientes+=1
                                else: escasos+=1
                            elif 'Sin capacidad' in line: sin_bolsa+=1
                            else: avisos+=1
                        relevos+='[MongeRelevo] Origen liberado' in line
                        edificios+='[MongeIman] Objetivo de edificio' in line
                        atraidas+='[MongeIman] Patrulla en ruta' in line
                        if '[MongeInicio] Regreso aceptado' in line: regresos+=1
                        if '[MongeInicio] Regreso sin puesto' in line: sin_puesto+=1
                    if 'count:' in line:
                        g,c,_=seguimiento.extraer(line)
                        g.pop('Fallecidas',None)
                        g.update({'Patrullas · '+x:v for x,v in c.items()})
                        for nombre,v in g.items():
                            picos[nombre]=max(picos.get(nombre,0),int(v))
                    if '[AI ' in line and any(k in line for k in eventos):
                        tipo='Expansion' if p.parent!=a.profile else p.suffix.lower()
                        if fuente is None:
                            fuente=tipo
                        if tipo==fuente:
                            key=next(k for k in eventos if k in line)
                            eventos[key]+=1
                            if key=='Despawning ':
                                n=re.search(r'Despawning (\d+)\s',line)
                                clase='sin cantidad' if not n else 'con cero' if int(n[1])==0 else 'con IA'
                                retiradas[clase]+=1
                            hora=seguimiento.hora(line)
                            if hora and codigo is not None and 0<=duracion<86400:
                                h,mn,s=map(int,hora.split(':'))
                                delta=(h*3600+mn*60+s-segundos)%86400
                                if delta<=duracion:
                                    bloque=tramos.setdefault(delta//600,dict.fromkeys(eventos,0))
                                    bloque[key]+=1
                                    if key=='Spawning ': ultima=max(delta,ultima or 0)
        except OSError:
            errores+=1
    inicio=datetime.fromtimestamp(d['inicio']).strftime('%d/%m/%Y · %H:%M:%S')
    fin='Fin no observado · informe recuperado, datos parciales'
    if codigo is not None:
        minutos,seg=divmod(max(0,duracion),60)
        cierre=datetime.fromtimestamp(d['inicio']+max(0,duracion))
        fin=f'{minutos} min {seg:02} s · código de salida {codigo} · Fin {cierre:%d/%m/%Y %H:%M:%S}'
    r=['MONGECO-OP    /    '+inicio,fin,d['perfil'],'','RENDIMIENTO DEL SERVIDOR']
    if fps:
        media=sum(fps)/len(fps)
        bajas=sum(x<35 for x in fps)
        r+=[f'FPS medios {media:.1f}   ·   mínimo registrado {min(fps):.1f}',
            f'{bajas} de {len(fps)} muestras por debajo de 35 FPS.']
        if len(fps)<5:
            r.append('Sesión corta o pocas muestras. Repite la prueba durante más tiempo.')
        elif media<35 or bajas/len(fps)>=.2:
            r.append('Prueba con menos patrullas y repite la misma ruta con los mismos jugadores.')
        elif bajas:
            r.append('Hay bajadas. Comprueba si se repiten en la misma zona.')
        else:
            r.append('Sin bajadas registradas bajo el umbral orientativo de 35 FPS.')
    else:
        r.append('Sin muestras de FPS. Revisa el RPT y logAverageFps tras un minuto de juego.')
    r.extend([f"Pico de RAM observado del proceso · {d['ram']/1048576:.2f} GiB" if d['ram'] else 'RAM sin muestras',
              'Los FPS son del servidor. El cliente puede rendir de otra forma.',
              '', 'EXPANSION AI    /    máximos observados'])
    for k in ['IA vivas','Patrullas']+sorted(set(picos)-{'IA vivas','Patrullas'}):
        r.append(f"{k}    {picos.get(k,'sin muestras')}")
    r.extend(['','BOTÍN Y REGRESO · registros script',
              f'IA con inventario · {revisadas}   Extras · {extras}   Tipos de suministros · {len(hallazgos)}' if revisadas else
              f'IA revisadas con inventario · {muestras}   Extras · {extras}   Con .45 ACP · {con_acp} ({cartuchos} cartuchos)' if muestras else
              f'Medición anterior · IA con al menos el 25 % · {suficientes}   Por debajo · {escasos+sin_bolsa}' if suficientes+escasos else 'Botín sin muestras',
              f'Avisos de suministros · {avisos}',
              f'Orígenes liberados tras bajas · {relevos}   Patrullas atraídas a zonas imán · {atraidas}   Destinos de edificio · {edificios}',
              f'Regresos aceptados · {regresos}   Sin puesto seguro · {sin_puesto}'])
    if sin_bolsa:
        r.append(f'IA sin espacio de inventario utilizable · {sin_bolsa}')
    if revisadas:
        r.extend([f'IA con munición extra · {con_reserva}   Reserva propia · {propias}   Cartuchos añadidos · {balas}',
                  'Suministros añadidos · '+(', '.join(sorted(hallazgos)) or 'ninguno')])
    if observaciones:
        r.extend(['','ESTADO DE LAS PATRULLAS',
                  f'{observaciones} lecturas · {vivos} observaciones de IA vivas · En cobertura · {cubiertos} · Bajo techo · {techo}',
                  'Una IA puede repetirse y estar en ambas categorías. Un techo puede ser un porche.'])
    if ram_rpt:
        r.insert(4,'Pico de memoria según RPT · %.2f GiB'%(ram_rpt/1048576))
    r.extend(['','CARGA Y DIAGNÓSTICO',
              'Lectura de AIPatrolSettings detectada' if leido else 'Lectura de AIPatrolSettings sin confirmar',
              f'Líneas de posible error en el RPT · {fallos}. Revisa el registro para conocer su causa.'])
    if excepciones:
        r.append(f'Excepciones MongeCo-op en script · {sum(excepciones.values())}')
        for funcion,n in sorted(excepciones.items()):
            r.append(f'{funcion} · {n}')
    if error_motor:
        r.append('El RPT registra un fallo fatal del motor del servidor.')
    if codigo is not None and codigo & 0xFFFFFFFF == 0xC0000374:
        r.append('0xC0000374 · Windows detectó corrupción de memoria del proceso. Causa sin determinar.')
    if fuente:
        altas,bajas,eliminadas=eventos.values()
        r.append(f'Eventos de aparición y retirada · {altas} y {bajas} ({fuente})')
        r.append('Retiradas con IA · %d   Limpiezas con cero · %d   Sin cantidad · %d'%tuple(retiradas.values()))
        r.append(f'Patrullas eliminadas según el registro · {eliminadas}. Se desconoce la causa.')
        if tramos:
            r.extend(['','TRAMOS DE 10 MIN · apariciones / retiradas / grupos eliminados'])
            for i in range(duracion//600+1):
                valores=' / '.join(map(str,tramos[i].values())) if i in tramos else 'sin eventos con hora'
                r.append(f'Min {i*10:03d} · {valores}')
            if ultima is not None and codigo is not None:
                minutos,seg=divmod(duracion-ultima,60)
                r.append(f'Desde la última aparición registrada con hora · {minutos} min {seg:02d} s')
            sin_hora=sum(eventos.values())-sum(sum(t.values()) for t in tramos.values())
            if sin_hora: r.append(f'Eventos sin hora válida en la sesión · {sin_hora}')
    if 'IA vivas' not in picos:
        r.append('Sin recuento global. Revisa AIPatrol y AIObjectPatrol en LogsSettings.json.')
    r+=['Los máximos pueden corresponder a momentos distintos. Evita sumarlos.',
        'Un evento puede afectar a varios bots. Sin datos no significa cero IA.']
    if d.get('roles'):
        r.extend(['','COMPORTAMIENTO CONFIGURADO AL ARRANCAR',*d['roles']])
    if errores:
        r.append(f'Lectura parcial · {errores} archivos inaccesibles.')
    if codigo:
        r.append('Salida con código distinto de cero. Revisa el último RPT antes de reiniciar.')
    return '\n'.join(r)


def finalizar(a,d,codigo):
    nombre=datetime.fromtimestamp(d['inicio']).strftime('%Y-%m-%d_%H-%M-%S-%f.txt')
    carpeta(a).mkdir(exist_ok=True)
    motor.write(carpeta(a)/nombre,resumen(a,d,codigo))
    pendiente=carpeta(a)/'pendiente.json'
    if pendiente.exists():
        pendiente.unlink()
    return nombre


def etiqueta(p):
    """Los informes antiguos solo guardan el inicio y la duración."""
    try:
        inicio=datetime.strptime(p.stem[:19],'%Y-%m-%d_%H-%M-%S')
        with p.open(encoding='utf-8-sig') as f:
            f.readline(512)
            linea=f.readline(512)
        base=f'{inicio:%d/%m/%Y}   ·   Inicio {inicio:%H:%M:%S}'
        explicito=re.search(r'Fin (\d\d/\d\d/\d{4} \d\d:\d\d:\d\d)',linea)
        tiempo=re.match(r'(\d+) min (\d+) s\b',linea)
        if explicito:
            fin=datetime.strptime(explicito[1],'%d/%m/%Y %H:%M:%S')
        elif tiempo:
            fin=inicio+timedelta(minutes=int(tiempo[1]),seconds=int(tiempo[2]))
        else:
            return base+'   ·   Fin no observado'
        formato='%H:%M:%S' if fin.date()==inicio.date() else '%d/%m/%Y %H:%M:%S'
        return base+'   ·   Fin '+fin.strftime(formato)
    except (OSError,ValueError,OverflowError):
        return p.stem


def mostrar(parent,a):
    archivos=sorted(carpeta(a).glob('????-??-??_*.txt'),reverse=True)
    if not archivos:
        messagebox.showinfo('Informes','El primer informe aparecerá al terminar una sesión iniciada desde el panel.',parent=parent)
        return
    top=tk.Toplevel(parent)
    top.title('Informes de sesión · MongeCo-op')
    top.transient(parent)
    elegir=ttk.Combobox(top,state='readonly',values=[etiqueta(p) for p in archivos])
    elegir.pack(fill='x',padx=14,pady=10)
    visor=ScrolledText(top,width=78,height=23,wrap='word',font=('Segoe UI',11),
                       bg='#f6f5ee',fg='#163034',padx=15,pady=12)
    visor.pack(fill='both',expand=True,padx=14,pady=(0,12))
    def leer(event=None):
        visor.config(state='normal')
        visor.delete('1.0','end')
        try:
            visor.insert('end',archivos[elegir.current()].read_text(encoding='utf8'))
        except OSError as e:
            visor.insert('end',str(e))
        visor.config(state='disabled')
    elegir.bind('<<ComboboxSelected>>',leer)
    elegir.current(0)
    leer()
