"""Controles compartidos entre el simulador y la instalación real."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import perfiles as pf
import conducta
import inicio
import mapas


class Reloj:
    HORAS = [f'{h:02d}:00' for h in range(24)]

    def __init__(self, parent, pendiente=None):
        self.fijo = tk.BooleanVar(parent, value=True)
        self.hora = tk.StringVar(parent, value=self.HORAS[9])
        if pendiente:
            self.fijo.trace_add('write', pendiente)
            self.hora.trace_add('write', pendiente)

    def mostrar(self, parent, side='top'):
        linea = ttk.Frame(parent)
        linea.pack(side=side, anchor='w')
        ttk.Checkbutton(linea, text='Hora fija al arrancar', variable=self.fijo).pack(side='left')
        horas = ttk.Combobox(linea, textvariable=self.hora, values=self.HORAS, width=6, height=12)
        horas.pack(side='left', padx=4)
        def estado(*_):
            horas.configure(state='readonly' if self.fijo.get() else 'disabled')
        self.fijo.trace_add('write', estado)
        estado()

    def cargar(self, datos):
        self.fijo.set(datos.get('diurno', True))
        self.hora.set(self.HORAS[datos.get('horaInicio', 9)])

    def valor(self):
        return self.HORAS.index(self.hora.get())

    def incluir(self, datos):
        if not self.fijo.get():
            datos['diurno'] = False
        if self.valor() != 9:
            datos['horaInicio'] = self.valor()


def mostrar(parent,title,body):
    top=tk.Toplevel(parent)
    top.title(title)
    top.transient(parent)
    view=ScrolledText(top,width=78,height=19,wrap='word',padx=12,pady=12)
    view.pack(fill='both',expand=True)
    view.insert('1.0',body)
    view.configure(state='disabled')
    ttk.Button(top,text='Cerrar',command=top.destroy).pack(pady=5)


def confirmar(parent,aviso,cambios):
    top=tk.Toplevel(parent)
    top.title('Aplicar configuración · Producción')
    top.transient(parent)
    top.grab_set()
    ttk.Label(top,text=aviso,wraplength=620,padding=10).pack(anchor='w')
    text=ScrolledText(top,width=78,height=14,wrap='word',padx=8,pady=8)
    text.pack(expand=True,fill='both')
    text.insert('1.0',cambios)
    text.configure(state='disabled')
    ttk.Label(top,text='Se guardará una copia. Se sustituirán patrullas, aparición, clima, ciclo y equipo de nuevas vidas.\\nLos ajustes manuales de patrullas y XML se perderán aunque la comparación no muestre cambios.',padding=8).pack()
    respuesta=[]
    def aceptar():
        respuesta.append(True)
        top.destroy()
    ttk.Button(top,text='Cancelar',command=top.destroy).pack(side='left',padx=8,pady=8)
    ttk.Button(top,text='Crear copia y aplicar',command=aceptar).pack(side='right',padx=8,pady=8)
    parent.wait_window(top)
    return bool(respuesta)


def editor(parent,rows,aceptar,mapa=None):
    top=tk.Toplevel(parent)
    top.title('IA rondadora · Facciones y patrullas')
    top.transient(parent)
    top.grab_set()
    body=ttk.Frame(top,padding=10)
    body.pack(fill='both',expand=True)
    body.columnconfigure(0,weight=1)
    titulo=tk.StringVar()
    ttk.Label(body,textvariable=titulo,font=('Segoe UI',11,'bold')).grid(sticky='w')
    tree=ttk.Treeview(body,columns=('fac','ruta','n','tam','ia','kit'),show='headings',height=6,selectmode='browse')
    for key,label,width in zip(tree['columns'],['Rol / facción','Recorrido','Patrullas','IA/grupo','Tope IA','Equipo'],[126,130,80,74,68,164]):
        tree.heading(key,text=label)
        tree.column(key,width=width)
    tree.grid(row=1,column=0,sticky='ew')
    scroll=ttk.Scrollbar(body,command=tree.yview)
    scroll.grid(row=1,column=1,sticky='ns')
    tree.configure(yscrollcommand=scroll.set)
    form=ttk.LabelFrame(body,text='Datos de una fila · pulsa Añadir o Actualizar para incorporarlos',padding=6)
    form.grid(row=2,column=0,sticky='ew',pady=6)
    campos={}
    controles={}
    ajustes={}
    recarga=tk.BooleanVar(top)
    def editar_conducta():
        def guardar(c,d):
            ajustes.clear()
            ajustes.update(c)
            for k,v in d.items(): campos[k].set(v)
            aviso.set(ajustes.get('rol','Plantilla')+' · pulsa Actualizar fila o Añadir fila')
        conducta.editor(top,campos['faccion'].get(),ajustes,
                        [campos[k].get() for k in ('precisionMin','precisionMax')],campos['saqueo'].get(),guardar)
    aviso=tk.StringVar()

    def rol(cambio=False):
        fac=campos['faccion'].get()
        fijo=fac==pf.SNIPER_ROLE
        if cambio:
            if ajustes and (ajustes['rol']=='Francotirador')!=fijo:
                ajustes.clear()
            aviso.set(ajustes.get('rol','Plantilla'))
            campos['kit'].set(pf.FACCIONES[fac][1])
            if not ajustes:
                fila_base=pf.fila(fac)
                for k in ('precisionMin','precisionMax'):
                    campos[k].set(fila_base[k])
            if fijo:
                for k,v in dict(min=1,max=1,ruta='ROAMING',saqueo='DEFAULT').items():
                    campos[k].set(v)
        for k in ('kit','ruta','min','max'):
            controles[k].configure(state='disabled' if fijo else ('readonly' if k in opciones else 'normal'))

    opciones={'faccion':list(pf.FACCIONES),'ruta':list(pf.RUTAS),'kit':pf.KITS,'saqueo':conducta.SAQUEO}
    for i,(k,label) in enumerate(zip(list(opciones)+list(pf.LIMITES),
                                     ['Rol / facción','Recorrido','Equipo','Saqueo']+pf.ETIQUETAS)):
        x,y=(i%2)*2,i//2
        ttk.Label(form,text=label).grid(row=y,column=x,sticky='w',padx=4)
        v=campos[k]=tk.StringVar()
        if k in opciones:
            box=ttk.Combobox(form,textvariable=v,values=opciones[k],state='readonly',width=19)
            if k=='faccion':
                box.bind('<<ComboboxSelected>>',lambda ev:rol(True))
        else:
            box=ttk.Entry(form,textvariable=v,width=10)
        controles[k]=box
        box.grid(row=y,column=x+1,sticky='w',padx=4,pady=1)

    ttk.Checkbutton(form,text='Recarga ilimitada contra infectados',variable=recarga).grid(
        row=7,column=2,columnspan=2,sticky='w',padx=4)

    def cargar(r):
        recarga.set(r.get('recargaInfectados',False))
        ajustes.clear()
        ajustes.update(r.get('conducta',{}))
        aviso.set(ajustes.get('rol','Plantilla de Expansion')+' · '+ajustes.get('bando',r['faccion']))
        for k,v in campos.items():
            v.set(r[k])
        rol()

    def indice():
        if not tree.selection():
            raise ValueError('Selecciona una fila.')
        return int(tree.selection()[0])

    def seleccionar(*_):
        if tree.winfo_exists() and tree.selection():
            cargar(rows[indice()])

    def refrescar(i):
        tree.delete(*tree.get_children())
        for j,r in enumerate(rows):
            tree.insert('','end',iid=str(j),values=(r.get('conducta',{}).get('rol',r['faccion']),'En posición' if r['faccion']==pf.SNIPER_ROLE or r.get('conducta',{}).get('puesto')=='Mantener posición' else pf.RUTAS[r['ruta']],r['grupos'],
                        f"{r['min']}–{r['max']}",r['grupos']*r['max'],r['kit']))
        titulo.set(pf.resumen(rows))
        if rows:
            key=str(min(i,len(rows)-1))
            tree.selection_set(key)
            tree.see(key)
            seleccionar()
        else:
            cargar(pf.fila('Civilian'))

    def datos():
        try:
            r={k:int(v.get()) if k in pf.LIMITES else v.get() for k,v in campos.items()}
        except ValueError:
            raise ValueError('Usa números enteros en los campos numéricos.')
        if ajustes: r['conducta']=ajustes.copy()
        if recarga.get() or (tree.selection() and 'recargaInfectados' in rows[indice()]):
            r['recargaInfectados']=recarga.get()
        if tree.selection() and 'puntos' in rows[indice()]:
            r['puntos']=rows[indice()]['puntos']
        pf.filas(pf.LIBRE,[r],mapa)
        return r

    def accion(modo):
        try:
            if modo=='Aceptar lista':
                if rows and datos()!=rows[indice()]:
                    raise ValueError('Hay cambios sin incorporar. Pulsa Actualizar fila o Añadir fila.')
                if not rows and not messagebox.askyesno('Sin IA','¿Desactivar las patrullas de Expansion?',parent=top):
                    return
                aceptar(pf.filas(pf.LIBRE,rows,mapa))
                top.destroy()
                return
            if modo=='Añadir fila':
                pf.exigir(len(rows)<100,'Máximo 100 filas.')
                i=len(rows)
                nueva=datos()
                nueva.pop("puntos",None)
                pf.filas(pf.LIBRE,rows+[nueva],mapa)
                rows.append(nueva)
            else:
                i=indice()
                if modo=='Eliminar fila':
                    rows.pop(i)
                else:
                    nueva=datos()
                    pf.filas(pf.LIBRE,rows[:i]+[nueva]+rows[i+1:],mapa)
                    rows[i]=nueva
            refrescar(i)
        except ValueError as exc:
            messagebox.showerror('Patrullas',str(exc),parent=top)

    tree.bind('<<TreeviewSelect>>',seleccionar)
    linea=ttk.Frame(body)
    linea.grid(row=3,column=0,sticky='ew')
    ttk.Button(linea,text='Comportamiento y dificultad…',command=editar_conducta).pack(side='left')
    ttk.Label(linea,textvariable=aviso).pack(side='left',padx=5)
    acciones=ttk.Frame(body)
    acciones.grid(row=4,column=0,pady=5)
    for nombre in ['Añadir fila','Actualizar fila','Eliminar fila','Aceptar lista']:
        ttk.Button(acciones,text=nombre,command=lambda n=nombre:accion(n)).pack(side='left',padx=3)
    refrescar(0)


class Barra:
    def __init__(self,parent,frame,level,datos,cargar,estado,produccion=False,servidor=None,mapa=None,iman=None):
        self.iman=iman
        self.nivel_anterior=level.get()
        self.terreno=mapa or tk.StringVar(master=parent,value=mapas.CHERNARUS)
        self.previo=self.terreno.get()
        self.ia=None
        self.inicio=None
        self.jugadores={}
        self.vision=None
        self.servidor=servidor
        self.level=level
        self.parent=parent
        self.datos=datos
        self.cargar=cargar
        self.estado=estado
        self.produccion=produccion
        for titulo,fn in [('Facciones y patrullas…',self.editar),('Mapa…',self.mapa),('Visión nocturna…',lambda:conducta.noche(self)),('Guardar como…',lambda:self.guardar(True)),
                          ('Importar…',self.importar),('Exportar…',lambda:self.guardar(False)),('Comparar…',self.comparar)]:
            ttk.Button(frame,text=titulo,command=lambda f=fn:self.run(f)).pack(side='left',expand=True,fill='x',padx=2)

    def run(self,fn):
        try:
            fn()
        except Exception as e:
            messagebox.showerror('Configuraciones',str(e),parent=self.parent)

    def nombre(self):
        return self.terreno.get()

    def elegir_nivel(self,evento=None):
        self.ia=None
        if self.iman is not None and pf.LATENTE in (self.nivel_anterior,self.level.get()):
            self.iman.set(self.level.get()!=pf.LATENTE)
        self.nivel_anterior=self.level.get()

    def cambiar_mapa(self,niveles):
        # Las coordenadas y los perfiles propios de un mapa no sirven en el otro.
        nuevo=self.nombre()
        if nuevo==self.previo: return False
        if (self.ia or self.inicio) and not messagebox.askyesno('Cambiar de mapa',
                'Las patrullas a medida y el inicio conjunto usan coordenadas de '+self.previo+
                '. Se retirarán del panel. Exporta antes el perfil si quieres conservarlo. ¿Continuar?',parent=self.parent,default='no'):
            self.terreno.set(self.previo)
            return False
        self.previo=nuevo
        self.ia=self.inicio=None
        niveles.configure(values=pf.POR_MAPA[nuevo])
        if self.level.get() not in pf.LEVELS:
            self.level.set(pf.DENSA if nuevo==mapas.LIVONIA else pf.LATENTE)
            self.elegir_nivel()
        self.estado.set('Mapa '+nuevo+' · mundo, copias e informes independientes · '+self.level.get())
        return True

    def incluir(self,d):
        if self.iman is not None and (not self.iman.get() or self.level.get()==pf.LATENTE):
            d['iman']=self.iman.get()
        if self.nombre()!=mapas.CHERNARUS: d['mapa']=self.nombre()
        if self.inicio: d['inicio']=self.inicio
        if self.vision is not None: d['vision']=self.vision.copy()
        if self.jugadores: d['jugadores']=self.jugadores.copy()
        if self.level.get()==pf.LIBRE:
            d['ia']=self.ia
        return d

    def aceptar(self,rows):
        self.ia=rows
        self.level.set(pf.LIBRE)
        self.nivel_anterior=pf.LIBRE
        self.estado.set(pf.resumen(rows)+' · '+('Pendiente de aplicar' if self.produccion else 'Pulsa Simular'))

    def filas(self):
        return pf.filas(self.level.get(),self.ia if self.level.get()==pf.LIBRE else None,self.nombre())

    def editar(self):
        editor(self.parent,self.filas(),self.aceptar,self.nombre())

    def mapa(self):
        from mapa import Mapa
        Mapa(self.parent,self.filas(),self.aceptar,self.servidor() if self.servidor else None,self.inicio,mapa=self.nombre())

    def apariciones(self,close):
        d=self.inicio or inicio.defecto()
        nombre_mapa=self.nombre()
        catalogo=mapas.terreno(nombre_mapa).catalogo
        top=tk.Toplevel(self.parent)
        top.title('Aparición humana · '+nombre_mapa)
        top.transient(self.parent)
        f=ttk.Frame(top,padding=12)
        f.pack(fill='both',expand=True)
        modo=tk.StringVar(value=d['modo'] if self.inicio else inicio.MODOS[int(close.get())])
        ttk.Combobox(f,textvariable=modo,values=inicio.MODOS,state='readonly').pack(fill='x')
        ttk.Label(f,text='Cercana · 50–150 m orientativos en cada vida, grupos de 5 min.\n'
                  'Conjunta · sorteo solo con Nueva partida.\n'
                  'Sin ubicación se busca cerca del primer nacimiento nativo.').pack(anchor='w',pady=6)
        linea=ttk.Frame(f)
        linea.pack(fill='x')
        campos={}
        for k,t in [('distancia','Al primero (m)'),('ventana','Ventana (s)'),('radio','Radio (m)')]:
            ttk.Label(linea,text=t).pack(side='left')
            campos[k]=tk.StringVar(value=d[k])
            ttk.Entry(linea,textvariable=campos[k],width=6).pack(side='left',padx=3)
        ttk.Label(f,text='5–20 m al primero · 30–1800 s · radio de búsqueda 30–500 m.\nCon ubicación · un único sorteo entre los puntos marcados.').pack(anchor='w',pady=5)
        nombres=list(catalogo)
        volver=tk.BooleanVar(value=d.get('volver',True))
        ttk.Checkbutton(f,text='Conjunta · volver al origen del grupo al morir',variable=volver).pack(anchor='w')
        previo=tk.StringVar(value=d.get('anterior','Sin recuperación'))
        ttk.Label(f,text='Partida existente sin origen guardado · para todos los personajes nuevos').pack(anchor='w')
        ttk.Combobox(f,textvariable=previo,values=['Sin recuperación',*nombres],state='readonly').pack(fill='x')
        puntos=d['puntos'].copy()
        caja=ttk.Frame(f)
        caja.pack(fill='both',expand=True)
        lista=tk.Listbox(caja,selectmode='multiple',exportselection=False,height=7,width=53)
        sc=ttk.Scrollbar(caja,command=lista.yview)
        sc.pack(side='right',fill='y')
        lista.configure(yscrollcommand=sc.set)
        lista.pack(fill='both',expand=True)
        for i,n in enumerate(nombres):
            v=catalogo[n]
            lista.insert('end',f"{v['categoria']} · {n}   {v['centro']}")
            if n in d['lugares']: lista.selection_set(i)
        def agregar(pt):
            puntos.append(pt)
            lista.insert('end',f'Personalizado · {pt}')
            lista.selection_set('end')
            lista.see('end')
        for pt in d['puntos']:
            lista.insert('end',f'Personalizado · {pt}')
            lista.selection_set('end')
        def elegir(*args): modo.set(inicio.MODOS[3])
        lista.bind('<<ListboxSelect>>',elegir)
        acciones=ttk.Frame(f)
        acciones.pack(fill='x',pady=5)
        categorias=list(dict.fromkeys(v['categoria'] for v in catalogo.values()))
        combo=ttk.Combobox(acciones,values=categorias,state='readonly',width=17)
        combo.current(0)
        combo.pack(side='left')
        def grupo():
            elegir()
            for i,n in enumerate(nombres):
                if catalogo[n]['categoria']==combo.get(): lista.selection_set(i)
        ttk.Button(acciones,text='Añadir categoría',command=grupo).pack(side='left')
        ttk.Button(acciones,text='Vaciar',command=lambda:lista.selection_clear(0,'end')).pack(side='left')
        def leer():
            sel=lista.curselection()
            try:
                numeros={k:int(v.get()) for k,v in campos.items()}
            except ValueError:
                raise ValueError('Usa números enteros para distancia, ventana y radio.')
            if not volver.get(): numeros['volver']=False
            elif previo.get() in nombres: numeros['anterior']=previo.get()
            return dict(modo=modo.get(),lugares=[n for i,n in enumerate(nombres) if i in sel],
                puntos=[p for i,p in enumerate(puntos,len(nombres)) if i in sel],
                **numeros)
        def mapa():
            from mapa import Mapa
            elegir()
            actual=leer()
            inicio.validar(dict(actual,modo=inicio.MODOS[2]),nombre_mapa)
            def aceptar(pts):
                if len(actual['puntos'])+len(pts)>30:
                    raise ValueError('Máximo de 30 puntos personalizados.')
                for pt in pts: agregar(pt)
            v=Mapa(top,self.filas(),None,self.servidor() if self.servidor else None,actual,aceptar,mapa=self.nombre())
            top.wait_window(v.top)
            top.grab_set()
        def guardar():
            valor=None
            if modo.get() in inicio.MODOS[2:]:
                valor=leer()
                inicio.validar(valor,nombre_mapa)
            self.inicio=valor
            close.set(modo.get()==inicio.MODOS[1])
            self.estado.set('Aparición · '+modo.get()+' · '+('Pendiente de aplicar' if self.produccion else 'Pulsa Simular'))
            top.destroy()
        pie=ttk.Frame(f)
        pie.pack(fill='x')
        for nombre,fn in [('Marcar en mapa…',mapa),('Cancelar',top.destroy),('Aceptar inicio',guardar)]:
            ttk.Button(pie,text=nombre,command=lambda fn=fn:self.run(fn)).pack(side='left',expand=True,fill='x')
        top.grab_set()

    def elegir(self):
        ruta=filedialog.askopenfilename(parent=self.parent,title='Selecciona un perfil o ensayo',
                    initialdir=str(pf.BIB),filetypes=[('Configuración','*.json')])
        return pf.importar(ruta) if ruta else None

    def importar(self):
        d=self.elegir()
        if d:
            self.cargar(d)
            self.previo=self.nombre()
            self.estado.set('Perfil importado · '+pf.resumen(pf.filas(d['level'],d.get('ia'),d.get('mapa')))+
                            (' · Pendiente de aplicar' if self.produccion else ' · Simulación local'))

    def guardar(self,biblioteca):
        d=pf.validar(self.datos())
        if biblioteca:
            pf.BIB.mkdir(exist_ok=True)
        ruta=filedialog.asksaveasfilename(parent=self.parent,initialdir=str(pf.BIB if biblioteca else pf.BASE),
             title='Elige un nombre nuevo',defaultextension='.json',filetypes=[('Configuración','*.json')])
        if ruta:
            try:
                pf.exportar(ruta,d)
            except FileExistsError:
                raise ValueError('Ya existe ese archivo. Usa un nombre nuevo para conservar el anterior.')
            self.estado.set('Perfil guardado en '+ruta)

    def comparar(self):
        d=self.elegir()
        if d:
            mostrar(self.parent,'Comparar · panel → archivo',pf.diferencias(self.datos(),d))
