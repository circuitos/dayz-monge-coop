import informes
import jugadores
from tkinter import simpledialog
from motor import *
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser
import simulador
import time
import perfiles as pf
import opciones
import seguimiento

def editor(parent,mission,fields,accept):
    names=equipo.catalog(mission) if mission else simulador.catalogo()
    top=tk.Toplevel(parent)
    top.title('Equipo personalizado · personajes nuevos')
    top.transient(parent)
    top.columnconfigure(1,weight=1)
    ttk.Label(top,text='Primero el objeto equipado y después sus accesorios, separados por espacios.').grid(row=0,columnspan=3,pady=8)
    values={}
    for i,(slot,title) in enumerate(equipo.SLOTS.items(),1):
        ttk.Label(top,text=title).grid(row=i,column=0,sticky='w')
        values[slot]=tk.StringVar(value=fields.get(slot,''))
        ttk.Entry(top,textvariable=values[slot],width=53).grid(row=i,column=1,sticky='ew')
    right=ttk.Frame(top,padding=8)
    right.grid(row=1,column=2,rowspan=len(values),sticky='nsew')
    query=tk.StringVar()
    dest=tk.StringVar(value='Inventario')
    ttk.Label(right,text='Buscar en types.xml' if mission else 'Buscar en los conjuntos').pack()
    ttk.Entry(right,textvariable=query).pack(fill='x')
    box=tk.Listbox(right,width=32,height=11,exportselection=False)
    box.pack(fill='both',expand=True)
    def search(*args):
        box.delete(0,'end')
        box.insert('end',*[n for n in names if query.get().lower() in n.lower()])
    query.trace_add('write',search)
    search()
    ttk.Combobox(right,values=list(equipo.SLOTS.values()),textvariable=dest,state='readonly').pack(fill='x')
    def add(*args):
        if box.curselection():
            v=values[next(k for k,t in equipo.SLOTS.items() if t==dest.get())]
            v.set((v.get()+' '+box.get(box.curselection()[0])).strip())
    box.bind('<Double-Button-1>',add)
    ttk.Button(right,text='Añadir al destino',command=add).pack(fill='x')
    def done():
        data={k:v.get().strip() for k,v in values.items() if v.get().strip()}
        try: equipo.preset(data)
        except ValueError as exc:
            messagebox.showerror('Equipo',str(exc),parent=top)
            return
        unknown=sorted({n for v in data.values() for n in v.split()}-set(names))
        if unknown and not messagebox.askyesno('Clases fuera del catálogo','¿Usar igualmente estas clases? '+', '.join(unknown),parent=top): return
        accept(data)
        top.destroy()
    ttk.Label(top,text='Comprueba huecos y capacidad en partida. El catálogo incluye objetos no equipables.').grid(row=16,columnspan=2)
    ttk.Button(top,text='Aceptar y volver',command=done).grid(row=16,column=2,pady=8)
    top.grab_set()

def produccion(w):
    w.title(f'MongeCo-op {jugadores.VERSION}   /   PRODUCCIÓN · servidor real')
    w.configure(bg='#132e32')
    w.option_add('*Font',('Segoe UI',10))
    w.columnconfigure(0,weight=1)
    style=ttk.Style()
    style.theme_use('clam')
    style.configure('.',background='#f6f5ee',foreground='#163034',padding=3)
    style.configure('TButton',background='#d7e6df',borderwidth=0,padding=(11,8))
    style.map('TButton',background=[('active','#a8d7c5')])
    style.configure('go.TButton',background='#f3bf63')
    tk.Label(w,text='PRODUCCIÓN     /     SERVIDOR REAL                    CHERNARUS     •     LIVONIA',bg='#132e32',fg='#bce5d2',font=('Segoe UI',12,'bold'),pady=16).grid(sticky='ew')
    body=ttk.Frame(w,padding=18)
    body.grid(sticky='nsew',padx=10)
    body.columnconfigure(1,weight=1)
    info=tk.StringVar(value='Empieza por comprobar las rutas. Abre la guía para el primer arranque.')
    meter=tk.StringVar(value='Sin proceso iniciado desde el panel')
    s,m,pw,level=[tk.StringVar() for _ in range(4)]
    close,rain=tk.BooleanVar(value=True),tk.BooleanVar(value=True)
    day=tk.StringVar(value='4')
    night=tk.StringVar(value='2')
    gear=tk.StringVar(value=equipo.VANILLA)
    custom={}
    def accept(data):
        custom.clear()
        custom.update(data)
        gear.set(equipo.CUSTOM)
    def edit():
        editor(w,server().m,custom if gear.get()==equipo.CUSTOM else equipo.SETS[gear.get()],accept)
    mapa=tk.StringVar(value=pf.mapas.CHERNARUS)
    paths=BASE/'rutas.json'
    try:
        x,y,*otro=read(paths) if paths.exists() else detect()
        s.set(x); m.set(y)
        if otro and otro[0] in pf.mapas.MAPAS: mapa.set(otro[0])
    except Exception: pass
    def server(): return Server(s.get().strip(),m.get().strip(),mapa.get())
    def run(fn):
        try:
            w.config(cursor='watch'); w.update_idletasks()
            r=fn()
            if isinstance(r,str): info.set(r)
        except Exception as e:
            messagebox.showerror('MongeCo-op • Revisa este paso',str(e))
        finally: w.config(cursor='')
    def choose(var):
        d=filedialog.askdirectory()
        if d: var.set(d)
    def row(i,title):
        ttk.Label(body,text=title,font=('Segoe UI',10,'bold')).grid(row=i,column=0,sticky='w',pady=4)
    for i,(name,var) in enumerate([('Servidor',s),('Workshop / 221100',m),('Clave de partida',pw)]):
        row(i,name)
        ttk.Entry(body,textvariable=var,width=48,show='•' if i==2 else '').grid(row=i,column=1,sticky='ew',padx=8)
        if i<2: ttk.Button(body,text='Elegir…',command=lambda v=var:choose(v)).grid(row=i,column=2,sticky='ew')
    ttk.Label(body,text='Solo al crear').grid(row=2,column=2)
    botin=tk.BooleanVar(value=True)
    atajos=tk.BooleanVar(value=True)
    level.set(pf.DENSA if mapa.get()==pf.mapas.LIVONIA else pf.LATENTE)
    iman=tk.BooleanVar(value=level.get()!=pf.LATENTE)
    reloj=opciones.Reloj(w)
    campos=dict(level=level,close=close,rain=rain,day=day,night=night,gear=gear)
    def datos():
        d=barra.incluir(dict({k:v.get() for k,v in campos.items()},custom=custom.copy()))
        if not botin.get(): d['botin']=False
        if not atajos.get(): d['atajos']=False
        reloj.incluir(d)
        return d
    cuentas={}
    def cargar(data):
        data=pf.validar(data)
        destino=data.get('mapa',pf.mapas.CHERNARUS)
        if destino!=mapa.get() and proc[0] and proc[0].poll() is None:
            raise ValueError('Detén el servidor antes de cambiar de mapa.')
        mapa.set(destino)
        combo.configure(values=pf.POR_MAPA[destino])
        barra.previo=destino
        barra.nivel_anterior=data['level']
        atajos.set(data.get('atajos',True))
        iman.set(data.get('iman',True))
        botin.set(data.get('botin',True))
        reloj.cargar(data)
        barra.inicio=data.get('inicio')
        barra.vision=data.get('vision')
        barra.jugadores=data.get('jugadores',{})
        barra.ia=data.get('ia')
        for k,v in campos.items(): v.set(data[k])
        custom.clear()
        custom.update(data['custom'])
    def validate():
        a=server()
        a.validate()
        dump(paths,[str(a.s),str(a.mods[0].parent),mapa.get()])
        if (a.d/'ajustes.json').exists():
            cuentas.clear()
            cuentas.update(a.cuentas())
            cargar(a.settings())
            if a.original.exists(): return a.terreno.nombre+' · Perfil instalado · '+level.get()+' · '+pf.resumen(pf.filas(level.get(),barra.ia,mapa.get()))
        return a.terreno.nombre+' · Rutas y mods comprobados. '+('Aplica el perfil tras cerrar el servidor.' if a.ai.exists() else 'Arranca para generar la plantilla.' if a.cfg.exists() else 'Elige una clave y prepara el servidor.')
    def prepare():
        a=server()
        result=a.prepare(pw.get(),close.get(),rain.get(),reloj.fijo.get(),reloj.valor())
        dump(paths,[str(a.s),str(a.mods[0].parent),mapa.get()])
        pw.set('')
        return result
    proc=[None]
    sesion=[None,0]
    ia_estado=tk.StringVar(value="Sin muestras de sesión")
    actual=[]
    def finalizar():
        if actual and proc[0].poll() is not None:
            a,d=actual
            nombre=informes.finalizar(a,d,proc[0].returncode)
            actual.clear()
            info.set('Informe disponible en Informes · '+nombre)
    def historial():
        finalizar()
        a=server()
        if not actual and (informes.carpeta(a)/'pendiente.json').exists():
            try: informes.recuperar(a)
            except ValueError: pass
        informes.mostrar(w,a)
    def borrar():
        finalizar()
        a=server()
        ruta=a.almacenamiento()
        informes.recuperar(a)
        respuesta=simpledialog.askstring('Borrar partida y empezar de cero',
            'Se retirarán los personajes, las bases, los vehículos y el botín guardado en\n'+str(ruta)+
            '\n\nSe conservarán los mods. Se hará una copia privada de la partida y los ajustes anteriores.'
            '\nSe aplicará el perfil y arrancará una partida nueva.'+
            ' Para confirmar escribe BORRAR.',parent=w)
        if respuesta!='BORRAR':
            return 'Operación cancelada. La partida sigue intacta.'
        if not apply(a): return 'Nueva partida cancelada.'
        copia=a.nueva_partida(a.ultima_copia)
        try:
            resultado=start()
        except Exception:
            stopped()
            if not ruta.exists():
                import inicio
                if a.settings().get('inicio'):
                    (a.profile/inicio.MARCA).unlink(missing_ok=True)
                (copia/'storage_1-original').rename(ruta)
                if (copia/'origen-anterior.json').exists():
                    (copia/'origen-anterior.json').rename(a.profile/inicio.ORIGEN)
            raise
        return str(resultado)+' · Copia anterior '+copia.name
    def start():
        finalizar()
        a=server()
        if a.original.exists() and (a.mision_pendiente() or not a.reloj_coincide(reloj.fijo.get(),reloj.valor()) or cuentas!=a.cuentas() or pf.diferencias(a.settings(),datos())!='Sin diferencias de juego.'):
            if not messagebox.askyesno('Cambios sin aplicar','Arrancar usará la configuración guardada en disco. ¿Continuar sin aplicar lo editado?',parent=w,default='no'):
                return
        registro=informes.preparar(a)
        instante=registro["inicio"]
        proc[0]=a.start()
        actual[:]=[a,registro]
        sesion[:]=[a.profile,instante]
        ia_estado.set('Esperando muestras de Expansion…')
        try: informes.guardar(a,registro)
        except OSError: return 'Servidor iniciado. No se pudo guardar el seguimiento. Mantén abierto el panel.'
        return 'Proceso iniciado. Comprueba el registro antes de entrar.' if a.original.exists() else 'Primer inicio. Espera a que se cargue la misión, cierra la consola del servidor y aplica el perfil.'
    def aplicar_arrancar():
        if apply(): return start()
    def apply(a=None):
        finalizar()
        a=a or server()
        informes.recuperar(a)
        stopped()
        a.owned()
        d=pf.validar(datos())
        rows=pf.filas(d['level'],d.get('ia'),d.get('mapa'))
        cambios=pf.diferencias(a.settings(),d)
        if a.mision_pendiente():
            cambios+=f'\nAplicar actualizará la misión a {jugadores.VERSION}.'
        if not a.reloj_coincide(reloj.fijo.get(),reloj.valor()):
            if cambios=='Sin diferencias de juego.': cambios=''
            cambios+='\nSe actualizará el reloj de arranque del servidor.'
        aviso=pf.resumen(rows)+'\n'+('Carga superior al perfil Intenso. Vigila los FPS.\n' if pf.totales(rows)[2]>26 else '')
        aviso+=(f'El reloj volverá a las {reloj.hora.get()} con cada arranque.\n' if reloj.fijo.get() else 'El reloj conservará la hora guardada.\n')
        jugadores.validar(d.get('jugadores',{}),cuentas)
        if d.get('vision')!=a.settings().get('vision'):
            aviso+='Se actualizará la visibilidad nocturna global de Expansion.\n'
        if cuentas!=a.cuentas():
            cambios+='\nCambian las cuentas locales. Comprueba las plazas en Por jugador.'
        if d.get('inicio'):
            aviso+='Inicio conjunto en init.c · '+('regreso al origen guardado' if d['inicio'].get('volver',True) else 'regreso nativo')+'.\n'
            if d['inicio'].get('anterior'):
                aviso+='Si falta el origen en esta partida, todos reaparecerán cerca de '+d['inicio']['anterior']+'.\n'
        elif a.settings().get('inicio'):
            aviso+='Se retirará el inicio conjunto de init.c.\n'
        if atajos.get(): aviso+='Atajos 1–8 para vidas nuevas en init.c.\n'
        if rows: aviso+='Relevo de patrullas'+(', zonas imán' if iman.get() else '')+(' y botín' if botin.get() else '')+' en init.c.\n'
        if d.get('jugadores') or a.settings().get('jugadores'):
            aviso+='Se actualizará init.c para nuevas vidas. Revisa las plazas.\n'
        if opciones.confirmar(w,aviso,cambios):
            return a.apply(**d,cuentas=cuentas)
    def contadores():
        profile=sesion[0] or server().profile
        titulo='IA · última muestra de sesión' if sesion[0] else 'IA · histórico del perfil'
        opciones.mostrar(w,titulo,seguimiento.informe(profile,sesion[1])[1])
    def parar():
        seguimiento.parada(w,proc[0],lambda:run(start))
    def restore():
        finalizar()
        a=server()
        informes.recuperar(a)
        d=filedialog.askdirectory(initialdir=str(a.copies),title='Elige la carpeta con fecha')
        if d and messagebox.askyesno('Restaurar mundo','Volverán también las contraseñas y personajes de esa fecha. ¿Continuar?'):
            result=a.restore(d)
            validate()
            return result
    def buttons(i,items):
        f=ttk.Frame(body)
        f.grid(row=i,columnspan=3,sticky='ew',pady=5)
        for k,(title,fn) in enumerate(items):
            f.columnconfigure(k,weight=1)
            ttk.Button(f,text=title,command=lambda x=fn:run(x),style='go.TButton' if title=='Arrancar' else 'TButton').grid(row=0,column=k,sticky='ew',padx=3)
    buttons(3,[('1   Comprobar',validate),('2   Preparar',prepare),('Arrancar',start),('Parar / reiniciar · conservar partida',parar),('Actividad IA',contadores)])
    herramientas=ttk.Frame(body)
    herramientas.grid(row=4,columnspan=3,sticky='ew',pady=4)
    barra=opciones.Barra(w,herramientas,level,datos,cargar,info,True,server,mapa,iman)
    row(5,'Mapa y patrullas')
    terrenos=ttk.Frame(body)
    terrenos.grid(row=5,column=1,sticky='w')
    elegir_mapa=ttk.Combobox(terrenos,textvariable=mapa,values=list(pf.mapas.MAPAS),state='readonly',width=11)
    elegir_mapa.pack(side='left')
    combo=ttk.Combobox(terrenos,textvariable=level,values=pf.POR_MAPA[mapa.get()],state='readonly',width=27)
    combo.pack(side='left',padx=6)
    def cambiar_mapa(ev=None):
        if proc[0] and proc[0].poll() is None:
            mapa.set(barra.previo)
            messagebox.showwarning('Servidor activo','Detén el servidor antes de cambiar de mapa.',parent=w)
            return
        if barra.cambiar_mapa(combo): run(validate)
    elegir_mapa.bind('<<ComboboxSelected>>',cambiar_mapa)
    combo.bind('<<ComboboxSelected>>',barra.elegir_nivel)
    ttk.Button(body,text='Aparición humana…',command=lambda:run(lambda:barra.apariciones(close))).grid(row=6,column=1,sticky='w')
    ttk.Checkbutton(body,text='Atajos 1–8',variable=atajos).grid(row=6,column=0,sticky='w')
    casillas=ttk.Frame(body)
    casillas.grid(row=7,column=1,sticky='w')
    ttk.Checkbutton(casillas,text='Lluvia reducida',variable=rain).pack(side='left')
    ttk.Checkbutton(casillas,text='Zonas imán de combate',variable=iman).pack(side='left',padx=10)
    ttk.Button(body,text='3   Aplicar',command=lambda:run(apply)).grid(row=5,column=2,rowspan=3,sticky='ew')
    ttk.Checkbutton(body,text='Botín IA ligero',variable=botin).grid(row=7,column=0,sticky='w')
    row(8,'Equipo común')
    ttk.Combobox(body,textvariable=gear,values=list(equipo.SETS)+[equipo.CUSTOM],state='readonly',width=22).grid(row=8,column=1,sticky='w')
    ttk.Button(body,text='Personalizar…',command=lambda:run(edit)).grid(row=8,column=1,sticky='e')
    ttk.Button(body,text='Por jugador…',command=lambda:run(lambda:jugadores.editor(w,barra,editor,server().m,cuentas))).grid(row=8,column=2)
    row(9,'Tiempo')
    line=ttk.Frame(body)
    line.grid(row=9,column=1,columnspan=2,sticky='w')
    for title,var in [('Día ×',day),('Noche adicional ×',night)]:
        ttk.Label(line,text=title).pack(side='left')
        ttk.Entry(line,textvariable=var,width=6).pack(side='left')
    reloj.mostrar(line,'left')
    preview=tk.StringVar()
    def rate(*args):
        try: preview.set('Noche efectiva × %g'%(float(day.get().replace(',','.'))*float(night.get().replace(',','.'))))
        except ValueError: preview.set('Revisa los valores')
    for var in (day,night): var.trace_add('write',rate)
    rate()
    ttk.Label(line,textvariable=preview).pack(side='left')
    buttons(10,[('DayZ',lambda:os.startfile('steam://run/221100')),('Crear copia',lambda:'Copia guardada en '+server().backup()),('Restaurar…',restore),('Informes',historial),('Diagnóstico',lambda:opciones.mostrar(w,'Instalación',server().diagnostico())),('Registros',lambda:os.startfile(str(server().profile))),('Guía',lambda:webbrowser.open((BASE/'LEEME.html').as_uri()))])
    ttk.Label(body,textvariable=info,wraplength=620,justify='left',font=('Segoe UI',10,'bold')).grid(row=11,columnspan=3,sticky='w',pady=8)
    tk.Label(w,textvariable=ia_estado,bg='#132e32',fg='#bce5d2').grid(sticky='ew')
    tk.Label(w,textvariable=meter,bg='#132e32',fg='#fff3ce',pady=12).grid(sticky='ew')
    def tick():
        try:
            p=proc[0]
            if p and p.poll() is not None:
                try: finalizar()
                except Exception as e: info.set('No se pudo guardar el informe · '+str(e))
                ia_estado.set('Servidor detenido · Actividad IA muestra registros históricos')
            status='Sin seguimiento de proceso' if not p else 'En ejecución' if p.poll() is None else 'Finalizado · código '+str(p.returncode)
            if p and p.poll() is None:
                try:
                    ia_estado.set('Última muestra · '+seguimiento.informe(*sesion)[0])
                except OSError:
                    ia_estado.set('Registro de IA no disponible')
                import csv
                usage=subprocess.check_output([str(Path(os.environ['SystemRoot'])/'System32/tasklist.exe'),'/FI','PID eq '+str(p.pid),'/FO','CSV','/NH'],creationflags=subprocess.CREATE_NO_WINDOW).decode('mbcs','replace')
                for fields in csv.reader(usage.splitlines()):
                    if len(fields)==5 and fields[1]==str(p.pid):
                        kb=re.sub('[^0-9]','',fields[4])
                        if kb:
                            if actual: actual[1]['ram']=max(actual[1]['ram'],int(kb))
                            status+='      RAM   %.2f GiB'%(int(kb)/1048576)
                logs=[x for x in sesion[0].glob('*.RPT') if x.stat().st_mtime>=sesion[1]]
                if logs:
                    log=max(logs,key=lambda x:x.stat().st_mtime)
                    with log.open('rb') as f:
                        anterior=actual[1]['previo'].get(log.name,[0,None]) if actual else [0,None]
                        stat=log.stat()
                        inicio=anterior[0] if anterior[1]==stat.st_ino and anterior[0]<=stat.st_size else 0
                        f.seek(max(inicio,stat.st_size-180000))
                        t=f.read().decode('utf8','ignore')
                    if re.search(r"Can.t compile|Cannot open file|Failed to load",t,re.I):
                        status+=' · Revisar RPT'
                    elif 'AIPatrolSettings.json' in t and 'Load existing setting file:' in t:
                        status+=' · Lectura de patrullas detectada'
                    for key,label in [('Average server FPS','FPS'),('Server memory usage','RAM'),('Memory usage','RAM')]:
                        hits=re.findall(key+r':\s*([\d.,]+(?:\s*(?:MB|GB|KB))?)',t,re.I)
                        if hits and label not in status: status+='      '+label+'   '+hits[-1]
            meter.set(status+'      •      127.0.0.1  /  2302')
        except (OSError,ValueError,subprocess.SubprocessError): pass
        finally: timer[0]=w.after(4500,tick)
    timer=[None]
    tick()
    if s.get() and m.get():
        try:
            info.set(validate())
            if (informes.carpeta(server())/'pendiente.json').exists():
                info.set('Informe recuperado · '+informes.recuperar(server()))
        except Exception as e: info.set(str(e))
    w.protocol('WM_DELETE_WINDOW',lambda:cerrar(True))
    def cerrar(salir=False):
        if proc[0] and proc[0].poll() is None:
            if not salir:
                messagebox.showwarning('Servidor activo','Para volver a Desarrollo, detén primero el servidor iniciado desde este panel.',parent=w)
                return
            if not messagebox.askyesno('Cerrar solo el panel','El servidor seguirá en ejecución y el informe será parcial. ¿Cerrar solo la aplicación?',parent=w,default='no'):
                return
            if actual:
                try: informes.guardar(*actual)
                except OSError: info.set('No se pudo guardar el seguimiento.')
        else:
            run(finalizar)
        if salir: w.master.salir=True
        w.after_cancel(timer[0])
        w.destroy()
    pie=ttk.Frame(w)
    pie.grid(sticky='ew')
    ttk.Button(pie,text='Volver a Desarrollo',command=cerrar).pack(side='left')
    style.configure('borrar.TButton',background='#922f2b',foreground='white')
    style.map('borrar.TButton',background=[('active','#75221e')])
    ttk.Button(pie,text='Aplicar y arrancar',style='go.TButton',command=lambda:run(aplicar_arrancar)).pack(side='left',expand=True)
    ttk.Button(pie,text='Nueva partida · borrar y arrancar…',style='borrar.TButton',command=lambda:run(borrar)).pack(side='left',expand=True)
    ttk.Button(pie,text='Cerrar aplicación',command=lambda:cerrar(True)).pack(side='right')

def main():
    root=tk.Tk()
    root.title(f'MongeCo-op {jugadores.VERSION}   /   Desarrollo')
    def cambiar():
        if not messagebox.askyesno('Cambiar a Producción',
                'Producción accede a Steam y permite modificar una instalación real y arrancar DayZ Server. '
                'Los ensayos no se transfieren. ¿Continuar en el PC anfitrión?',default='no',parent=root):
            return
        win=tk.Toplevel(root)
        root.withdraw()
        try:
            produccion(win)
            root.wait_window(win)
        finally:
            if win.winfo_exists(): win.destroy()
            if getattr(root,'salir',False): root.destroy()
            else: root.deiconify()
    simulador.panel(root,editor,cambiar)
    root.mainloop()
if __name__=='__main__': main()
