"""Ensayos locales sin ejecutables, instalación, sockets ni configuración de Producción."""
import json
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from datetime import datetime
from xml.dom import minidom
import xml.etree.ElementTree as ET

import equipo
import jugadores
import perfiles as pf
from opciones import Barra
from motor import BASE, LEVELS, ajustar_mundo, ajustar_partida, patrols, check, dump, read

CARPETA = BASE / 'Desarrollo'
INICIO = dict(level='Equilibrado', day='4', night='2', gear=equipo.VANILLA,
              close=True, rain=True, custom={})
SPAWN = b"""<playerspawnpoints><fresh>
<group_params><enablegroups>true</enablegroups><lifetime>120</lifetime><counter>2</counter></group_params>
<spawn_params><min_dist_player>65</min_dist_player><max_dist_player>150</max_dist_player></spawn_params>
<generator_params><grid_width>200</grid_width><grid_height>200</grid_height><grid_density>4</grid_density></generator_params>
<generator_posbubbles>
<group name="EjemploA"><pos x="100" z="200"/><pos x="200" z="200"/></group>
<group name="EjemploB"><pos x="500" z="300"/><pos x="600" z="300"/></group>
</generator_posbubbles></fresh></playerspawnpoints>"""
CLIMA = b'<weather enable="0"><rain><thresholds min="0.6"/><limits max="1.0"/></rain></weather>'
RELOJ = 'serverTimeAcceleration = 4;\nserverNightTimeAcceleration = 2;\nserverTimePersistent = 1;\n'


def catalogo():
    return sorted({nombre for grupo in equipo.SETS.values()
                   for lista in grupo.values() for nombre in lista.split()})


def plantilla():
    from mapa import fuentes
    return fuentes()[0]


def simular(datos):
    datos=pf.validar(datos)
    d, n = datos['day'], datos['night']
    try:
        d, n = (float(str(x).replace(',', '.')) for x in (d,n))
    except ValueError:
        raise ValueError('Usa números entre 0,1 y 64 en los dos multiplicadores.')
    archivos = ajustar_partida(RELOJ, dict(version=123, PlayerData={}), d, n,
                               equipo.VANILLA if datos.get('jugadores') else datos['gear'], datos['custom'])
    mundo = ajustar_mundo({'cfgplayerspawnpoints.xml':SPAWN, 'cfgweather.xml':CLIMA},
                          datos['close'], datos['rain'])
    muestra=plantilla()
    if datos['level'] in (pf.LIBRE,pf.ia19.VIVO):
        rows=pf.filas(datos['level'],datos.get('ia'))
        errantes=sum(r['grupos'] for r in rows if r['ruta']=='ROAMING')
        locales=sum(r['ruta']=='ROAMING_LOCAL' for r in rows)
        check(errantes<=200,'El simulador admite hasta 200 patrullas errantes.')
        cantidad=sum(x['Behaviour']=='ROAMING' for x in muestra['Patrols'])
        tipos=len(muestra['Patrols'])-cantidad
        for i in range(cantidad+1,errantes+1):
            muestra['Patrols'].append(dict(Behaviour='ROAMING',Waypoints=[[100*i,0,100]],LoadBalancingCategory='Survivor'))
        for i in range(tipos,locales):
            muestra['Patrols'].append(dict(Behaviour='ROAMING_LOCAL',ObjectClassName='Land_Mil_Ejemplo'+str(i),LoadBalancingCategory='MilitaryRoaming'))
    ia = patrols(muestra,datos['level'],datos.get('ia'))
    archivos['AIPatrolSettings.json'] = ia
    topes = {k:v[0]['MaxPatrols'] for k,v in ia['LoadBalancingCategories'].items()}
    grupos = topes.pop('Global')
    filas = []
    total = 0
    for cat, limite in topes.items():
        p = next(p for p in ia['Patrols'] if p['LoadBalancingCategory']==cat)
        cantidad = limite*p['NumberOfAIMax']
        total += cantidad
        filas.append(f"{cat:<12} {limite} grupos   {cantidad:>2} IA   {p['Faction']} · {p['Behaviour']}")
    check(grupos==sum(topes.values()), 'Los límites de patrullas no coinciden.')
    sp = ET.fromstring(mundo['cfgplayerspawnpoints.xml']).find('fresh')
    wx = ET.fromstring(mundo['cfgweather.xml'])
    clima = 'XML desactivado'
    if wx.get('enable')=='1':
        clima = 'umbral ' + wx.find('rain/thresholds').get('min') + ' · máximo ' + wx.find('rain/limits').get('max')
    resumen = [
        datos['level']+' · '+pf.resumen(pf.filas(datos['level'],datos.get('ia'))), '', *filas, '',
        f"Día ×{d:g}  ·  Noche ×{d*n:g}",
        f"En 10 min reales avanzan {d*10:g} min de día o {d*n*10:g} min de noche.",
        f"Lluvia · {clima}",
        f"Aparición · {sp.findtext('group_params/lifetime')} s por grupo · "
        f"{sp.findtext('spawn_params/min_dist_player')}–{sp.findtext('spawn_params/max_dist_player')} m orientativos",
        '']
    if 'vision' in datos:
        archivos['AISettings · solo cambios']={pf.ia19.NOCHE:datos['vision']}
        resumen.append('Visión nocturna global · 0 / 1 · %d / %d m'%(datos['vision']['0'],datos['vision']['1']))
    for i,r in enumerate(pf.filas(datos['level'],datos.get('ia')),1):
        if 'conducta' in r: resumen.append(f"Grupo {i} · "+pf.ia19.ver(r))
    resumen.extend(['','Equipo · '+datos['gear']])
    prendas = datos['custom'] if datos['gear']==equipo.CUSTOM else equipo.SETS[datos['gear']]
    resumen.extend(equipo.SLOTS[k]+' · '+v for k,v in prendas.items())
    desconocidas = {x for v in prendas.values() for x in v.split()}-set(catalogo())
    if desconocidas:
        resumen.append('Fuera de la muestra, sin verificar · '+', '.join(sorted(desconocidas)))
    if datos.get('jugadores'):
        resumen.extend(['','EQUIPO POR JUGADOR · solo nuevas vidas'])
        for plaza,dato in datos['jugadores'].items():
            resumen.append(plaza+' · '+jugadores.descripcion(dato))
        resumen.append('El resto usa el equipo común. La misión se genera en Producción con identificadores locales.')
    resumen.extend(['', 'Muestra orientativa. Los orígenes automáticos pueden variar en Producción. Revisa el mapa del anfitrión antes de aplicar.'])
    salida = {'Resumen':'\n'.join(resumen)}
    for nombre, obj in archivos.items():
        salida[nombre] = obj if isinstance(obj,str) else json.dumps(obj,ensure_ascii=False,indent=2)
    for nombre, xml in mundo.items():
        salida[nombre] = '\n'.join(x for x in minidom.parseString(xml).toprettyxml(indent='  ').splitlines() if x.strip())
    return salida


def guardar(datos):
    simular(datos)
    CARPETA.mkdir(exist_ok=True)
    nombre = datetime.now().strftime('%Y-%m-%d_%H-%M-%S-%f.json')
    dump(CARPETA/nombre,datos)
    return nombre


def copias():
    return sorted((p.name for p in CARPETA.glob('????-??-??_??-??-??-??????.json')
                   if p.is_file() and not p.is_symlink()),reverse=True)


def recuperar(nombre):
    check(nombre in copias(), 'Selecciona una copia de Desarrollo.')
    datos = read(CARPETA/nombre)
    simular(datos)
    return datos


def panel(root, editor, cambiar):
    root.configure(bg='#132e32')
    root.columnconfigure(0,weight=1)
    root.rowconfigure(2,weight=1)
    root.option_add('*Font',('Segoe UI',10))
    cab = tk.Frame(root,bg='#132e32',padx=15,pady=10)
    cab.grid(sticky='ew')
    tk.Label(cab,text='DESARROLLO   /   Simulador local',font=('Segoe UI',14,'bold'),
             fg='#bce5d2',bg='#132e32').pack(side='left')
    ttk.Button(cab,text='Pasar a Producción…',command=cambiar).pack(side='right')
    tk.Label(root,text='Sin servidor ni acceso remoto  ·  Plantillas ficticias  ·  Sin conexión a Steam',
             bg='#132e32',fg='#fff3ce',pady=6).grid(sticky='ew')
    base=ttk.Frame(root,padding=14)
    base.grid(sticky='nsew')
    base.columnconfigure(1,weight=1)
    base.rowconfigure(0,weight=1)
    izq=ttk.Frame(base,padding=(0,0,14,0))
    izq.grid(row=0,column=0,sticky='ns')
    der=ttk.Frame(base)
    der.grid(row=0,column=1,sticky='nsew')
    der.columnconfigure(0,weight=1)
    der.rowconfigure(1,weight=1)
    estado=tk.StringVar()
    variables={k:(tk.BooleanVar if type(v) is bool else tk.StringVar)(value=v)
               for k,v in INICIO.items() if k!='custom'}
    custom={}
    vistas={}
    selector=ttk.Combobox(der,state='readonly')
    selector.grid(row=0,column=0,sticky='ew',pady=(0,6))
    texto=ScrolledText(der,width=63,height=21,wrap='word',font=('Consolas',10),padx=10,pady=10)
    texto.grid(row=1,column=0,sticky='nsew')

    def ver(*args):
        texto.configure(state='normal')
        texto.delete('1.0','end')
        texto.insert('1.0',vistas.get(selector.get(),'Pulsa Simular para revisar los ajustes actuales.'))
        texto.configure(state='disabled')

    def pendiente(*args):
        vistas.clear()
        selector.configure(values=[])
        selector.set('')
        ver()
        estado.set('Cambios pendientes de simular')

    def datos():
        return barra.incluir(dict({k:v.get() for k,v in variables.items()},custom=custom.copy()))

    def ejecutar(fn):
        try:
            fn()
        except Exception as exc:
            messagebox.showerror('Desarrollo · Revisa el ensayo',str(exc),parent=root)

    def probar():
        nueva=simular(datos())
        vistas.clear()
        vistas.update(nueva)
        selector.configure(values=list(vistas))
        selector.current(0)
        ver()
        estado.set('Simulación completada · Elige un archivo en el desplegable para inspeccionarlo.')

    def cargar(data):
        barra.vision=data.get('vision')
        barra.jugadores=data.get("jugadores",{})
        barra.ia=data.get("ia")
        custom.clear()
        custom.update(data['custom'])
        for k,var in variables.items():
            var.set(data[k])
        probar()

    def aceptar(campos):
        custom.clear()
        custom.update(campos)
        variables['gear'].set(equipo.CUSTOM)

    def editar():
        nombre=variables['gear'].get()
        editor(root,None,custom if nombre==equipo.CUSTOM else equipo.SETS[nombre],aceptar)

    def guardar_actual():
        probar()
        nombre=guardar(datos())
        lista.configure(values=copias())
        lista.set(nombre)
        estado.set('Ajustes guardados en Desarrollo / '+nombre)

    def boton(titulo,fn):
        ttk.Button(izq,text=titulo,command=lambda:ejecutar(fn)).pack(fill='x',pady=2)

    selector.bind('<<ComboboxSelected>>',ver)
    for k,titulo,opciones in [('level','Patrullas',pf.NIVELES),
                             ('gear','Equipo común',list(equipo.SETS)+[equipo.CUSTOM])]:
        ttk.Label(izq,text=titulo).pack(anchor='w')
        combo=ttk.Combobox(izq,textvariable=variables[k],values=opciones,state='readonly')
        combo.pack(fill='x')
        if k=='level':
            combo.bind('<<ComboboxSelected>>',lambda ev:setattr(barra,'ia',None))
    boton('Personalizar equipo…',editar)
    boton('Por jugador…',lambda:jugadores.editor(root,barra,editor))
    for k,titulo in [('close','Aparición cercana'),('rain','Lluvia reducida')]:
        ttk.Checkbutton(izq,text=titulo,variable=variables[k]).pack(anchor='w')
    for k,titulo in [('day','Día ×'),('night','Noche adicional ×')]:
        fila=ttk.Frame(izq)
        fila.pack(fill='x',pady=2)
        ttk.Label(fila,text=titulo).pack(side='left')
        ttk.Entry(fila,textvariable=variables[k],width=7).pack(side='right')
    boton('Simular',probar)
    boton('Guardar ensayo',guardar_actual)
    lista=ttk.Combobox(izq,values=copias(),state='readonly',width=29)
    lista.pack(fill='x',pady=4)
    if lista['values']: lista.current(0)
    boton('Recuperar ensayo',lambda:cargar(recuperar(lista.get())))
    boton('Valores iniciales',lambda:cargar(INICIO))
    herramientas=ttk.Frame(root,padding=4)
    herramientas.grid(sticky='ew')
    barra=Barra(root,herramientas,variables['level'],datos,cargar,estado)
    barra.pendiente=pendiente
    tk.Label(root,textvariable=estado,fg='#bce5d2',bg='#132e32',pady=8,wraplength=730).grid(sticky='ew')
    for var in variables.values(): var.trace_add('write',pendiente)
    probar()
