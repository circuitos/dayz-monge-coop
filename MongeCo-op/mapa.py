"""Mapa local opcional de orígenes, sin acceso a red ni ubicación de jugadores."""
import copy
import math
import inicio
import json
import mapas
import tkinter as tk
from tkinter import ttk, messagebox
import xml.etree.ElementTree as ET
import perfiles as pf

DIR=pf.BASE/'Cartografia'
LADO=mapas.terreno().lado
COLORES=dict(Civilian='#63f7aa',Raiders='#ff7168',West='#73caff',East='#ffaf42',
              Guards='#fff47e',Mercenaries='#da9fff')
COLORES[pf.SNIPER_ROLE]='#ff984c'
LUGARES=mapas.terreno().lugares

def pixel(pt,size,lado=LADO):
    return pt[0]*size/lado,(lado-pt[1])*size/lado

def metros(x,y,size,lado=LADO):
    return [round(x*lado/size),round(lado-y*lado/size)]

def fuentes(server=None,mapa=None):
    ref=server.terreno.referencia if server else mapas.terreno(mapa).referencia
    edificios=ref['edificios']
    if server:
        path=server.original if server.original.exists() else server.ai
        pf.exigir(path.is_file(),'Falta la plantilla original de Expansion. Usa Desarrollo para ver la referencia.')
        obj=json.loads(path.read_text(encoding='utf-8-sig'))
        archivo=server.m/'mapgrouppos.xml'
        if archivo.is_file():
            edificios={}
            for _,e in ET.iterparse(archivo):
                if e.get('name','').startswith('Land_Mil_') and e.get('pos'):
                    x,_,z=map(float,e.get('pos').split())
                    edificios.setdefault(e.get('name'),[]).append([round(x),round(z)])
                e.clear()
        nombre='Plantilla del anfitrión · edificios '+('de misión' if archivo.is_file() else 'de referencia')
    else:
        items=[dict(Behaviour='ROAMING',LoadBalancingCategory='Survivor',
                    Waypoints=[[x,0,z] for x,z in grupo]) for grupo in ref['grupos']]
        items.extend(dict(Behaviour='ROAMING_LOCAL',LoadBalancingCategory='MilitaryRoaming',
                          ObjectClassName=k) for k in edificios)
        obj=dict(m_Version=32,LoadBalancingCategories={},Patrols=items)
        nombre='Desarrollo · orígenes estimados de la misión oficial'
    return obj,edificios,nombre

def candidatos(rows,obj,edificios,mapa=None):
    # La vista conserva las filas sin origen para que el usuario pueda completarlas.
    vacias=[i for i,r in enumerate(rows) if 'puntos' in r and len(r['puntos'])<r['grupos']]
    validas=copy.deepcopy(rows)
    for i in vacias:
        validas[i]['puntos']=[[j+1,1] for j in range(rows[i]['grupos'])]
    data=pf.patrullas(obj,pf.LIBRE,validas,vista=True,mapa=mapa)
    pts=[[] for r in rows]
    for p in data['Patrols']:
        if p['LoadBalancingCategory']==pf.SNIPER_ROLE:
            i=next(n for n,r in enumerate(rows) if r['faccion']==pf.SNIPER_ROLE)
        else:
            i=int(p['LoadBalancingCategory'].rsplit('_',1)[1])-1
        if 'puntos' in rows[i]:
            continue
        if p.get('ObjectClassName'):
            puntos=edificios.get(p['ObjectClassName'],[])
        else:
            puntos=[]
            vectores=p['Waypoints']
            for v in vectores if p.get('UseRandomWaypointAsStartPoint') else vectores[:1]:
                x,h,z=map(float,v.strip('<> ').replace(',',' ').split() if isinstance(v,str) else v)
                puntos.append([round(x),round(z)])
        for punto in puntos:
            if punto not in pts[i]:
                pts[i].append(punto)
    return [r.get('puntos',pts[i]) for i,r in enumerate(rows)]


def riesgo(pt,radio,rows,pts):
    nivel=0
    for fila,origenes in zip(rows,pts):
        amenaza=fila.get('conducta',{}).get('ThreatDistanceLimit')
        for origen in origenes:
            d=math.dist(pt,origen)
            if d<=radio+(amenaza or 0): return 2
            if d+radio>=fila['desde'] and d-radio<=fila['hasta']: nivel=1
    return nivel


def en_rango(pt,rows,pts):
    return sum(r['desde']<=math.dist(pt,p)<=r['hasta']
               for r,origenes in zip(rows,pts) for p in origenes)


class Mapa:
    def __init__(self,parent,rows,aceptar,server=None,config=None,marcar=None,mapa=None):
        self.terreno=mapas.terreno(mapa)
        self.lado=self.terreno.lado
        self.guerra=any(rows==pf.filas(n) for n in pf.GUERRAS if n in pf.POR_MAPA[self.terreno.nombre])
        self.marcar=marcar
        self.nuevos=[]
        self.humanos=inicio.centros(config,mapa) if config and config['modo']==inicio.MODOS[3] else []
        self.radio=config['radio'] if config else 0
        pf.exigir(rows or marcar or self.humanos,'Crea una fila o selecciona ubicaciones de inicio.')
        self.obj,self.edif,fuente=fuentes(server,mapa)
        self.rows=copy.deepcopy(rows)
        self.original=copy.deepcopy(rows)
        self.pts=candidatos(rows,self.obj,self.edif,mapa)
        self.aceptar=aceptar
        self.fondos={}
        capas_disponibles=['Vista aérea']
        if self.terreno.nombre==mapas.CHERNARUS and (DIR/'Senderismo.png').is_file(): capas_disponibles.insert(0,'Senderismo')
        self.capa=tk.StringVar(master=parent,value=capas_disponibles[0])
        self.top=t=tk.Toplevel(parent)
        t.title('MongeCo-op  /  '+self.terreno.nombre+' · '+fuente)
        t.geometry('%dx%d'%(min(1160,t.winfo_screenwidth()-60),min(830,t.winfo_screenheight()-90)))
        t.rowconfigure(1,weight=1)
        t.columnconfigure(0,weight=1)
        t.protocol('WM_DELETE_WINDOW',self.cancelar)
        self.indice=0
        self.seleccion=0
        self.zoom=2 if self.guerra else 0
        self.mover=None
        self.historial=[]
        self.todas=tk.BooleanVar(value=True)
        self.labels=tk.BooleanVar(value=self.capa.get()=="Vista aérea")
        self.anillos=tk.StringVar(value='Seleccionado')
        cab=tk.Frame(t,bg='#132e32',pady=7)
        cab.grid(row=0,columnspan=2,sticky='ew')
        tk.Label(cab,text='  '+self.terreno.nombre.upper()+'    /    '+fuente,bg='#132e32',fg='#ccf6de',font=('Segoe UI',10,'bold')).pack(side='left')
        for nombre,cmd in [('Ampliar',self.ampliar),('+',lambda:self.escala(1)),('−',lambda:self.escala(-1)),('Centrar',self.centrar)]:
            ttk.Button(cab,text=nombre,width=8,command=cmd).pack(side='right',padx=2)
        capas=ttk.Combobox(cab,width=13,textvariable=self.capa,state='readonly',values=capas_disponibles)
        capas.pack(side='right',padx=3)
        capas.bind('<<ComboboxSelected>>',self.cambiar_capa)
        self.cv=cv=tk.Canvas(t,background='#102524',highlightthickness=0,cursor='crosshair')
        cv.grid(row=1,column=0,sticky='nsew')
        clave=tk.Frame(t,bg='#132e32')
        clave.grid(row=2,columnspan=2,sticky='ew')
        for f in dict.fromkeys(r['faccion'] for r in rows):
            tk.Label(clave,text='● '+pf.FACCIONES[f][0],fg=COLORES[f],bg='#132e32',padx=7).pack(side='left')
        panel=ttk.Frame(t,padding=9)
        panel.grid(row=1,column=1,sticky='ns')
        panel.columnconfigure(0,weight=1)
        panel.rowconfigure(3,weight=1)
        self.combo=ttk.Combobox(panel,width=31,state='readonly',values=[
            f"{i+1} · {r.get('conducta',{}).get('rol',pf.FACCIONES[r['faccion']][0])} · {'En posición' if r['faccion']==pf.SNIPER_ROLE or r.get('conducta',{}).get('puesto')=='Mantener posición' else pf.RUTAS[r['ruta']]}" for i,r in enumerate(rows)])
        self.combo.grid(row=0,sticky='ew')
        if rows: self.combo.current(0)
        self.combo.bind('<<ComboboxSelected>>',self.cambiar)
        self.estado=tk.StringVar()
        ttk.Label(panel,textvariable=self.estado,wraplength=275).grid(row=1,sticky='w',pady=4)
        self.leyenda=tk.Label(panel,bg='#132e32',anchor='w',padx=5)
        self.leyenda.grid(row=2,sticky='ew')
        caja=ttk.Frame(panel)
        caja.grid(row=3,sticky='nsew')
        self.lista=tk.Listbox(caja,height=4,width=28,exportselection=False,font=('Consolas',10))
        sc=ttk.Scrollbar(caja,command=self.lista.yview)
        sc.pack(side='right',fill='y')
        self.lista.configure(yscrollcommand=sc.set)
        self.lista.pack(fill='both',expand=True)
        self.lista.bind('<<ListboxSelect>>',self.elegir)
        self.lista.bind('<Double-Button-1>',lambda e:self.centrar())
        ttk.Checkbutton(panel,text='Ver otras filas',variable=self.todas,command=self.dibujar).grid(row=4,sticky='w')
        ttk.Checkbutton(panel,text='Localidades orientativas',variable=self.labels,command=self.dibujar).grid(row=5,sticky='w')
        modos=ttk.Combobox(panel,state='readonly',textvariable=self.anillos,values=['Seleccionado','Toda la fila','Sin radios'])
        modos.grid(row=6,sticky='ew')
        modos.bind('<<ComboboxSelected>>',lambda e:self.dibujar())
        self.radios=tk.Frame(panel,bg='#132e32')
        self.radios.grid(row=7,sticky='ew',pady=3)
        self.edits=[]
        campo=ttk.Frame(panel)
        campo.grid(row=8)
        for nombre in ('X','Z'):
            ttk.Label(campo,text=nombre).pack(side='left')
            v=tk.StringVar()
            self.edits.append(v)
            ttk.Entry(campo,textvariable=v,width=9).pack(side='left')
        for n,items in enumerate([[('Añadir X/Z',lambda:self.escribir(True)),('Mover X/Z',lambda:self.escribir(False))],
                                   [('Quitar punto',self.quitar),('Deshacer',self.deshacer)],
                                   [('Nuevo trazado',self.nuevo),('Automáticos',self.auto)]]):
            fila=ttk.Frame(panel)
            fila.grid(row=9+n,sticky='ew')
            for label,fn in items:
                ttk.Button(fila,text=label,command=fn).pack(side='left',expand=True,fill='x')
        if marcar or not rows:
            for widget in panel.grid_slaves():
                if int(widget.grid_info()['row'])>=8: widget.grid_remove()
        if marcar:
            ttk.Button(panel,text='Deshacer punto humano',command=self.deshacer_inicio).grid(row=9,sticky='ew')
        if marcar or self.humanos:
            tk.Label(clave,text='◆ Inicio    blanco · sin cruce    ámbar · activación    rojo · posible amenaza',fg='white',bg='#132e32').pack(side='left')
        ttk.Label(panel,text='Clic para añadir centros humanos. Acepta el mapa y después el inicio.' if marcar else 'Clic en el mapa para añadir. Arrastra un punto de la fila activa para moverlo. Botón derecho para desplazar. Rueda para acercar.',wraplength=265).grid(row=12,pady=4)
        self.info=tk.StringVar(value='Orígenes posibles · no muestra IA en vivo')
        pie=ttk.Frame(t,padding=4)
        pie.grid(row=3,columnspan=2,sticky='ew')
        ttk.Button(pie,text='Aceptar mapa',command=self.guardar).pack(side='right')
        ttk.Button(pie,text='Cancelar',command=self.cancelar).pack(side='right')
        ttk.Label(pie,textvariable=self.info).pack(side='left')
        cv.bind('<ButtonPress-1>',self.pulsar)
        cv.bind('<ButtonRelease-1>',self.soltar)
        cv.bind('<B1-Motion>',self.arrastre)
        cv.bind('<Motion>',self.posicion)
        cv.bind('<Button-3>',lambda e:cv.scan_mark(e.x,e.y))
        cv.bind('<B3-Motion>',lambda e:cv.scan_dragto(e.x,e.y,gain=1))
        cv.bind('<MouseWheel>',lambda e:self.escala(1 if e.delta>0 else -1,e))
        cv.bind('<Configure>',lambda e:self.dibujar())
        t.bind('<Escape>',lambda e:self.cancelar())
        self.cargar_capa()
        t.update_idletasks()
        self.refrescar()
        if self.guerra:
            self.enfocar(self.terreno.foco,cv.winfo_width()/2,cv.winfo_height()/2)
        t.grab_set()

    def cargar_capa(self):
        # La retícula de 1 km del plano mide 117,19 px. El reborde no es terreno.
        sendero=self.capa.get()=='Senderismo'
        archivo='Senderismo.png' if sendero else self.terreno.imagen
        if archivo not in self.fondos:
            self.fondos[archivo]=tk.PhotoImage(master=self.top,file=str(DIR/archivo))
        fondo=self.fondos[archivo]
        factor=4//(2**self.zoom)
        self.size=(1800 if sendero else 2048)//factor
        if sendero:
            self.im=tk.PhotoImage(master=self.top)
            self.top.tk.call(str(self.im),'copy',str(fondo),'-from',22,22,1822,1706,
                             '-subsample',factor,factor)
        else:
            self.im=fondo if factor==1 else fondo.subsample(factor)

    def cambiar_capa(self,*args):
        x,y=self.cv.winfo_width()/2,self.cv.winfo_height()/2
        a,b=self.origen()
        pt=metros(self.cv.canvasx(x)-a,self.cv.canvasy(y)-b,self.size,self.lado)
        self.labels.set(self.capa.get()=='Vista aérea')
        self.cargar_capa()
        self.dibujar()
        self.enfocar(pt,x,y)

    def ampliar(self):
        self.top.state('normal' if self.top.state()=='zoomed' else 'zoomed')

    def origen(self):
        return max(0,(self.cv.winfo_width()-self.size)//2),max(0,(self.cv.winfo_height()-self.size)//2)

    def xy(self,pt):
        a,b=self.origen()
        x,y=pixel(pt,self.size,self.lado)
        return a+x,b+y

    def coord(self,e):
        a,b=self.origen()
        return metros(self.cv.canvasx(e.x)-a,self.cv.canvasy(e.y)-b,self.size,self.lado)

    def posicion(self,e):
        x,z=self.coord(e)
        n=en_rango((x,z),self.rows,self.pts)
        self.info.set(f'X {x}   Z {z} m   ·   {2**self.zoom}×   ·   {n} orígenes en rango antes de cupos y esperas')

    def enfocar(self,pt,x,y):
        u,v=self.xy(pt)
        self.cv.xview_moveto((u-x)/max(self.size,self.cv.winfo_width()))
        self.cv.yview_moveto((v-y)/max(self.size,self.cv.winfo_height()))

    def centrar(self):
        if self.rows and self.pts[self.indice]:
            self.enfocar(self.pts[self.indice][self.seleccion],self.cv.winfo_width()/2,self.cv.winfo_height()/2)

    def escala(self,paso,e=None):
        nivel=max(0,min(2,self.zoom+paso))
        if nivel==self.zoom:return
        x,y=(e.x,e.y) if e else (self.cv.winfo_width()/2,self.cv.winfo_height()/2)
        a,b=self.origen()
        pt=metros(self.cv.canvasx(x)-a,self.cv.canvasy(y)-b,self.size,self.lado)
        self.zoom=nivel
        self.cargar_capa()
        self.dibujar()
        self.enfocar(pt,x,y)

    def cambiar(self,*args):
        self.indice=self.combo.current()
        self.seleccion=0
        self.refrescar()
        self.centrar()

    def elegir(self,*args):
        if self.lista.curselection():
            self.seleccion=self.lista.curselection()[0]
            self.actualizar()

    def actualizar(self):
        pts=self.pts[self.indice]
        for var,v in zip(self.edits,pts[self.seleccion] if pts else ('','')):
            var.set(v)
        self.dibujar()

    def refrescar(self):
        if not self.rows:
            self.estado.set('Sin patrullas')
            self.dibujar()
            return
        i=self.indice
        r=self.rows[i]
        self.combo.current(i)
        self.pts=candidatos(self.rows,self.obj,self.edif,self.terreno.nombre)
        pts=self.pts[i]
        self.seleccion=max(0,min(self.seleccion,len(pts)-1))
        tipo='Manual' if 'puntos' in r else ('Edificios estimados' if r['ruta']=='ROAMING_LOCAL' else 'Automático')
        self.estado.set(f"{tipo} · {len(pts)} puntos · límite {r['grupos']} patrullas")
        self.leyenda.configure(text=r.get('conducta',{}).get('bando',r['faccion'])+'    /    X, Z en metros',fg=COLORES[r['faccion']])
        self.lista.delete(0,'end')
        for k,(x,z) in enumerate(pts,1):
            self.lista.insert('end',f'{k:3}   {x:5}   {z:5}')
        if pts:
            self.lista.selection_set(self.seleccion)
            self.lista.see(self.seleccion)
        for w in self.radios.winfo_children():w.destroy()
        for key,label,col in anillos(r):
            tk.Label(self.radios,text=f"{label}   {dict(r,**r.get('conducta',{}))[key]:g} m",fg=col,bg='#132e32',anchor='w',padx=6).pack(fill='x')
        self.actualizar()

    def dibujar(self):
        c=self.cv
        c.delete('all')
        a,b=self.origen()
        c.configure(scrollregion=(0,0,max(c.winfo_width(),self.size),max(c.winfo_height(),self.size)))
        c.create_image(a,b,image=self.im,anchor='nw')
        if self.capa.get()=='Senderismo':
            c.create_text(a+self.size/2,b+self.im.height()+13,text='Franja sur sin cobertura · cambia a Vista aérea',fill='white')
        if self.guerra:
            x,y=self.xy(self.terreno.foco)
            radio=pf.RADIO*self.size/self.lado
            c.create_oval(x-radio,y-radio,x+radio,y+radio,outline='#fff',width=3,dash=(9,5),tags='sector')
            c.create_text(x,y-radio+13,text=self.terreno.sector+' · radio de orígenes 2,5 km',fill='white',font=('Segoe UI',10,'bold'))
        if self.labels.get():
            for nom,x,z in self.terreno.lugares:
                u,v=self.xy([x,z])
                c.create_text(u+1,v+1,text=nom,fill='black',font=('Segoe UI',9,'bold'))
                c.create_text(u,v,text=nom,fill='#fdf7df',font=('Segoe UI',9,'bold'))
        if self.rows and self.anillos.get()!='Sin radios':
            for j,pt in enumerate(self.pts[self.indice]):
                if self.anillos.get()=='Seleccionado' and j!=self.seleccion:continue
                x,y=self.xy(pt)
                fila=self.rows[self.indice]
                for k,_,col in anillos(fila):
                    r=dict(fila,**fila.get('conducta',{}))[k]*self.size/self.lado
                    if j==self.seleccion:
                        c.create_oval(x-r,y-r,x+r,y+r,outline='#173037',width=4,dash=(5,4) if k=='retirada' else ())
                    c.create_oval(x-r,y-r,x+r,y+r,outline=col,width=2 if j==self.seleccion else 1,dash=(5,4) if k=='retirada' else ())
        for i in sorted(range(len(self.rows)),key=lambda i:i==self.indice):
            if i!=self.indice and not self.todas.get():continue
            for j,pt in enumerate(self.pts[i]):
                x,y=self.xy(pt)
                activo=i==self.indice
                sel=activo and j==self.seleccion
                tam=7 if sel else 5 if activo else 3
                c.create_oval(x-tam,y-tam,x+tam,y+tam,outline='#112926' if self.capa.get()=='Senderismo' else ('white' if activo else '#152825'),
                              fill=COLORES[self.rows[i]['faccion']],width=2 if sel else 1)
                if sel:
                    c.create_rectangle(x-28,y-28,x+28,y-9,fill='#112926',outline='white')
                    c.create_text(x,y-18,text=f'{i+1} · {j+1}',fill='white',font=('Segoe UI',10,'bold'))

        for pt in self.humanos+self.nuevos:
            x,y=self.xy(pt)
            r=self.radio*self.size/self.lado
            color=('white','#ffbf28','#ff344e')[riesgo(pt,self.radio,self.rows,self.pts)]
            c.create_oval(x-r,y-r,x+r,y+r,outline=color,width=2,dash=(4,2))
            c.create_polygon(x,y-8,x+8,y,x,y+8,x-8,y,fill=color,outline='black',width=2,tags='inicio')

    def deshacer_inicio(self):
        if self.nuevos:
            self.nuevos.pop()
            self.dibujar()

    def pulsar(self,e):
        if self.marcar:
            pt=self.coord(e)
            if not all(0<v<self.lado for v in pt): return self.aviso('Marca dentro de '+self.terreno.nombre+'.')
            if pt in self.humanos+self.nuevos: return self.aviso('Punto repetido.')
            self.nuevos.append(pt)
            self.dibujar()
            return
        if not self.rows: return
        x,y=self.cv.canvasx(e.x),self.cv.canvasy(e.y)
        def dist(p):
            u,v=self.xy(p)
            return (x-u)**2+(y-v)**2
        pts=self.pts[self.indice]
        j=min(range(len(pts)),key=lambda j:dist(pts[j]),default=None)
        if j is not None and dist(pts[j])<=81:
            self.seleccion=j
            self.refrescar()
            self.mover=(e.x,e.y)
        else:
            self.mover=None
            self.modificar(self.coord(e),True)

    def arrastre(self,e):
        if self.mover:
            self.posicion(e)
            x,y=self.cv.canvasx(e.x),self.cv.canvasy(e.y)
            self.cv.delete('cursor')
            self.cv.create_oval(x-7,y-7,x+7,y+7,outline='white',width=3,tags='cursor')

    def soltar(self,e):
        self.cv.delete('cursor')
        if self.mover and abs(e.x-self.mover[0])+abs(e.y-self.mover[1])>3:
            self.modificar(self.coord(e),False)
        self.mover=None

    def escribir(self,nuevo):
        try: pt=[int(v.get()) for v in self.edits]
        except ValueError:return self.aviso('Indica X y Z en metros enteros.')
        self.modificar(pt,nuevo)

    def aviso(self,s):
        messagebox.showwarning('Mapa',s,parent=self.top)

    def aplicar(self,pts):
        r=self.rows[self.indice]
        if pts is not None and 'puntos' not in r:
            if not messagebox.askyesno('Usar posiciones manuales',
                'Esta fila pasará a puntos fijos del mapa. Cada punto será un candidato independiente. '
                'Se sustituyen los orígenes automáticos y el vínculo a edificios de esta fila. '
                'Comprueba que los puntos estén en tierra y fuera de edificios. ¿Continuar?',parent=self.top,default='no'):
                return False
        self.historial.append((self.indice,copy.deepcopy(r)))
        if pts is None:r.pop('puntos',None)
        else:r['puntos']=pts
        self.refrescar()
        return True

    def modificar(self,pt,nuevo):
        pts=list(self.pts[self.indice])
        if self.capa.get()=='Senderismo' and pixel(pt,self.size,self.lado)[1]>=self.im.height():return self.aviso('Usa Vista aérea para la franja sur.')
        if not all(0<v<self.lado for v in pt):return self.aviso('Elige una posición dentro del mapa.')
        if pt in pts:return self.aviso('El punto ya existe en esta fila.')
        if nuevo:
            if len(pts)>=200:return self.aviso('Máximo de 200 puntos por fila.')
            pts.append(pt)
        elif pts:pts[self.seleccion]=pt
        else:return self.aviso('Añade primero un punto.')
        if self.aplicar(pts) and nuevo:
            self.seleccion=len(pts)-1
            self.refrescar()

    def quitar(self):
        pts=list(self.pts[self.indice])
        if pts:
            pts.pop(self.seleccion)
            self.aplicar(pts)

    def nuevo(self):
        if 'puntos' not in self.rows[self.indice] or messagebox.askyesno('Nuevo trazado','¿Vaciar los puntos de esta fila?',parent=self.top):
            self.aplicar([])

    def auto(self):
        if 'puntos' in self.rows[self.indice]:self.aplicar(None)

    def deshacer(self):
        if self.historial:
            self.indice,r=self.historial.pop()
            self.rows[self.indice]=r
            self.seleccion=0
            self.refrescar()

    def guardar(self):
        if self.marcar:
            try: self.marcar(self.nuevos)
            except ValueError as exc: return self.aviso(str(exc))
            self.top.destroy()
            return
        try:
            rows=pf.filas(pf.LIBRE,self.rows,self.terreno.nombre)
            pf.patrullas(self.obj,pf.LIBRE,rows,mapa=self.terreno.nombre)
        except ValueError as exc:
            return self.aviso(str(exc))
        if rows!=self.original:self.aceptar(rows)
        self.top.destroy()

    def cancelar(self):
        if (not self.nuevos and self.rows==self.original) or messagebox.askyesno('Mapa','¿Descartar las ediciones del mapa?',parent=self.top):
            self.top.destroy()


ANILLOS=[('desde','Exclusión','#ffbd5b'),('hasta','Activación','#6aeaff'),('retirada','Retirada','#f0c2ff')]


def anillos(fila):
    if 'conducta' not in fila: return ANILLOS
    return ANILLOS+[('ThreatDistanceLimit','Amenaza máx.','#ff8876'),('NoiseInvestigationDistanceLimit','Ruido máx.','#e0e875')]
