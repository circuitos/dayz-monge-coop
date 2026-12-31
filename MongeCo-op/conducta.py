"""Ajustes por patrulla y visibilidad nocturna de Expansion AI 1.9.88."""
import tkinter as tk
from tkinter import ttk, messagebox

VIVO='Chernarus Vivo'
# Puntería mínima y máxima, amenaza, ruido, flanqueo, formación, escala,
# dispersión, movimiento, respuesta, postura y saqueo.
ROLES={
    'Civil':(30,40,200,150,40,'File',2.4,1.0,'WALK','SPRINT','STANDING','BANDAGES | FOOD | CLOTHING | UPGRADE'),
    'Superviviente':(40,60,350,250,85,'RANDOM',2.0,.8,'RANDOM_NONSTATIC','SPRINT','STANDING','ALL'),
    'Bandido solitario':(40,60,400,300,120,'File',1.8,.7,'RANDOM_NONSTATIC','SPRINT','STANDING','ALL'),
    'Banda organizada':(40,60,400,300,150,'RANDOM',2.2,.7,'JOG','SPRINT','STANDING','ALL'),
    'Mercenario':(50,70,500,350,180,'Column',1.9,.4,'JOG','SPRINT','STANDING','WEAPONS | BANDAGES | UPGRADE'),
    'Militar':(50,70,550,400,200,'Vee',2.5,.4,'JOG','SPRINT','STANDING','DEFAULT'),
    'Guardia':(50,70,400,300,70,'File',1.6,.3,'WALK','JOG','STANDING','NONE'),
    'Escolta':(50,70,430,310,100,'Column',1.4,.2,'WALK','SPRINT','STANDING','DEFAULT'),
    'Francotirador':(50,75,700,300,80,'File',1.5,0,'STATIC','SPRINT','PRONE','NONE')
}
SAQUEO=['ALL','DEFAULT','NONE','BANDAGES | FOOD | CLOTHING | UPGRADE','WEAPONS | BANDAGES | UPGRADE','WEAPONS | BANDAGES','FOOD | BANDAGES']
DIFICULTAD={'Prudente':.75,'Normal':1,'Veterano':1.2}
VELOCIDADES=['WALK','JOG','SPRINT','RANDOM_NONSTATIC','STATIC']
LISTAS={
 'Formation':('Formación',['RANDOM','Column','File','Vee','Wall','InvColumn','InvFile','InvVee','Circle','CircleDot','Star','StarDot']),
 'Speed':('Velocidad habitual',VELOCIDADES),
 'UnderThreatSpeed':('Bajo amenaza',VELOCIDADES),
 'DefaultStance':('Postura habitual',['STANDING','CROUCHED','PRONE']),
 'EnableFlankingOutsideCombat':('Flanqueo sin combate',['Heredar','Activar']),
 'puesto':('Recorrido',['Según ruta','Mantener posición'])
}
NUM={
 'ThreatDistanceLimit':('Amenaza máxima (m)',1,2000),
 'NoiseInvestigationDistanceLimit':('Investigar ruido (m)',1,2000),
 'MaxFlankingDistance':('Flanqueo máximo (m)',1,1000),
 'FormationScale':('Escala de formación',.1,10),
 'FormationLooseness':('Dispersión',0,10),
 'DamageMultiplier':('Daño causado ×',.1,3),
 'DamageReceivedMultiplier':('Daño recibido ×',.1,3),
 'HeadshotResistance':('Resistencia cabeza (0–1)',0,.9),
 'SniperProneDistanceThreshold':('Tiro tumbado desde (m)',0,2000),
 'DefaultLookAngle':('Orientación (°)',0,359)
}
ETIQUETAS={k:v[0] for k,v in {**LISTAS,**NUM}.items()}
ETIQUETAS.update(rol='Rol',bando='Facción del tirador')
NOCHE='LightingConfigMinNightVisibilityMeters'


def modelo(rol,dificultad='Normal'):
    lo,hi,amenaza,ruido,flanco,form,escala,disp,vel,reac,postura,saqueo=ROLES[rol]
    factor=DIFICULTAD[dificultad]
    fijo=rol=='Francotirador'
    c=dict(rol=rol,ThreatDistanceLimit=amenaza,NoiseInvestigationDistanceLimit=ruido,
           MaxFlankingDistance=flanco,Formation=form,FormationScale=escala,FormationLooseness=disp,
           Speed=vel,UnderThreatSpeed=reac,DefaultStance=postura,EnableFlankingOutsideCombat='Heredar' if fijo else 'Activar',
           DamageMultiplier=1,DamageReceivedMultiplier=1,HeadshotResistance=0,
           SniperProneDistanceThreshold=150 if fijo else 0,DefaultLookAngle=0,
           puesto='Mantener posición' if fijo else 'Según ruta')
    return dict(conducta=c,precisionMin=round(lo*factor),precisionMax=round(hi*factor),saqueo=saqueo)


# Ruido, flanco, formación, escala, dispersión, postura y reacción en los perímetros.
PERIMETROS={
    'Bandido solitario':(180,140,'File',1.8,.5,'CROUCHED','JOG'),
    'Banda organizada':(270,210,'InvVee',2.4,.35,'STANDING','JOG'),
    'Militar':(360,300,'Vee',3.0,.2,'CROUCHED','JOG'),
    'Mercenario':(310,260,'Column',2.6,.25,'CROUCHED','JOG'),
    'Guardia':(180,100,'Wall',2.0,.2,'CROUCHED','JOG')
}


def discreta(r):
    c=r['conducta']
    ruido,flanco,form,escala,disp,postura,reaccion=PERIMETROS[c['rol']]
    c.update(NoiseInvestigationDistanceLimit=ruido,MaxFlankingDistance=flanco,
             Formation=form,FormationScale=escala,FormationLooseness=disp,
             DefaultStance=postura,UnderThreatSpeed=reaccion)
    if c['puesto']!='Mantener posición':
        c['Speed']='WALK'
    if c['rol'] in ('Bandido solitario','Banda organizada'):
        r['saqueo']='WEAPONS | BANDAGES'


def validar(r):
    if 'conducta' not in r: return
    c=r['conducta']
    if not isinstance(c,dict) or set(c)-{'bando'}!=set(ETIQUETAS)-{'bando'} or not isinstance(c.get('rol'),str) or c['rol'] not in ROLES:
        raise ValueError('Revisa los campos del comportamiento.')
    sniper=r['faccion']=='Sniper Patrol'
    if sniper!=(c['rol']=='Francotirador') or (sniper and (c['puesto']!='Mantener posición' or c['Speed']!='STATIC')):
        raise ValueError('El tirador requiere Sniper Patrol, posición fija y velocidad STATIC.')
    if 'bando' in c and (not sniper or c['bando'] not in ('West','East','Raiders')):
        raise ValueError('Facción del tirador incorrecta.')
    for k,(nombre,opciones) in LISTAS.items():
        if c[k] not in opciones: raise ValueError('Revisa '+nombre)
    for k,(nombre,lo,hi) in NUM.items():
        if type(c[k]) not in (int,float) or not lo<=c[k]<=hi:
            raise ValueError(f'{nombre} debe estar entre {lo} y {hi}.')
    if r['precisionMin']<1:
        raise ValueError('Usa puntería mínima de 1 o más. Expansion puede heredar la precisión global al poner 0.')
    if (c['Speed']=='STATIC')!=(c['puesto']=='Mantener posición'):
        raise ValueError('Con velocidad STATIC selecciona Mantener posición.')


def aplicar(p,r):
    if 'conducta' not in r: return
    c=r['conducta']
    for k in (*NUM,'Formation','Speed','UnderThreatSpeed','DefaultStance'):
        p[k]=c[k]
    p['EnableFlankingOutsideCombat']=1 if c['EnableFlankingOutsideCombat']=='Activar' else -1
    if c['puesto']=='Mantener posición':
        p.update(Behaviour='HALT',Speed='STATIC')
    if 'bando' in c: p['Faction']=c['bando']


def vivo(fila):
    rows=[]
    for fac,rol,n,lo,hi,prob in [
        ('Civilian','Civil',3,1,2,85),('Raiders','Bandido solitario',3,1,1,65),
        ('Raiders','Banda organizada',2,2,3,60),('West','Militar',2,2,3,80),
        ('Guards','Guardia',2,1,2,75),('Sniper Patrol','Francotirador',2,1,1,40)]:
        r=fila(fac,n)
        r.update(modelo(rol),min=lo,max=hi,prob=prob)
        if fac=='Guards':
            r.update(ruta='ROAMING',puntos=[[4038,11793],[4774,10603],[2460,5155],[7780,14745]])
            r['conducta'].update(puesto='Mantener posición',Speed='STATIC')
        if fac=='Sniper Patrol':
            r.update(puntos=[[1710,14110],[4580,10740],[1450,13710],[4260,11140]],desde=750,hasta=2100)
        rows.append(r)
    return rows


def ver(r):
    if 'conducta' not in r: return 'Valores de la plantilla'
    c=r['conducta']
    return (f"{c['rol']} · amenaza {c['ThreatDistanceLimit']:g} m · ruido {c['NoiseInvestigationDistanceLimit']:g} m"
            f" · puntería {r['precisionMin']}–{r['precisionMax']} · {c['Formation']} · {c['Speed']} → {c['UnderThreatSpeed']}")


def validar_noche(v):
    if not isinstance(v,dict) or set(v)!={'0','1'} or any(type(x) is not int or not 1<=x<=1000 for x in v.values()):
        raise ValueError('Visibilidad mínima por iluminación 0 y 1 entre 1 y 1000 metros.')


def cambios_noche(a,valor):
    import motor
    control=a.d/'vision-original.json'
    antes=motor.read(control) if control.exists() else {}
    if valor is None and not antes: return {}
    ruta=a.profile/'ExpansionMod/Settings/AISettings.json'
    if not ruta.is_file(): raise ValueError('Falta AISettings.json. Completa el primer inicio de Expansion.')
    cfg=motor.read(ruta)
    if cfg.get('m_Version')!=20 or not isinstance(cfg.get(NOCHE),dict):
        raise ValueError('Se esperaba AISettings v20 con visibilidad nocturna. No se aplicaron cambios.')
    actual=cfg[NOCHE]
    if antes and antes['aplicado']!=actual:
        raise ValueError('Visibilidad nocturna modificada fuera del panel. Revisa la copia antes de aplicar.')
    original=antes['original'] if antes else actual
    nuevo={**actual,**valor} if valor else original
    cfg[NOCHE]=nuevo
    return {ruta:cfg,control:dict(original=original,aplicado=nuevo) if valor else {}}


def noche(barra):
    top=tk.Toplevel(barra.parent)
    top.title('Visión nocturna global · Expansion')
    top.transient(barra.parent)
    top.grab_set()
    f=ttk.Frame(top,padding=16)
    f.pack()
    activo=tk.BooleanVar(value=barra.vision is not None)
    ttk.Checkbutton(f,text='Personalizar mínimos nocturnos para todas las IA',variable=activo).grid(columnspan=2,sticky='w')
    cajas={}
    for i,(k,t,v) in enumerate([('0','Iluminación 0 · noche clara (m)',100),('1','Iluminación 1 · noche oscura (m)',10)],1):
        ttk.Label(f,text=t).grid(row=i,column=0,sticky='w')
        cajas[k]=tk.StringVar(value=(barra.vision or {}).get(k,v))
        ttk.Entry(f,textvariable=cajas[k],width=8).grid(row=i,column=1)
    ttk.Label(f,text='Se usa el modo de iluminación del servidor. Al desmarcar y aplicar se recuperan los valores previos. Los valores propuestos son de referencia.',wraplength=390).grid(row=3,columnspan=2,pady=9)
    def aceptar():
        try:
            v={k:int(x.get()) for k,x in cajas.items()} if activo.get() else None
            if v is not None: validar_noche(v)
        except ValueError:
            messagebox.showerror('Visión','Usa enteros de 1 a 1000 metros.',parent=top)
            return
        barra.vision=v
        if hasattr(barra,"pendiente"): barra.pendiente()
        barra.estado.set('Visión global pendiente de aplicar o simular.')
        top.destroy()
    ttk.Button(f,text='Cancelar',command=top.destroy).grid(row=4,column=0)
    ttk.Button(f,text='Aceptar',command=aceptar).grid(row=4,column=1)



def editor(parent,faccion,actual,precision,saqueo,aceptar):
    top=tk.Toplevel(parent)
    top.title('Comportamiento y dificultad de la patrulla')
    top.transient(parent)
    top.grab_set()
    f=ttk.Frame(top,padding=12)
    f.pack()
    sniper=faccion=='Sniper Patrol'
    sugerido={'Civilian':'Civil','Raiders':'Banda organizada','West':'Militar','East':'Militar',
              'Guards':'Guardia','Mercenaries':'Mercenario','Sniper Patrol':'Francotirador'}[faccion]
    rol=tk.StringVar(value=actual.get('rol',sugerido))
    dificultad='Normal'
    for tipo in DIFICULTAD:
        d=modelo(rol.get(),tipo)
        if tuple(map(str,precision))==(str(d['precisionMin']),str(d['precisionMax'])):
            dificultad=tipo
            break
    else:
        dificultad='Personalizada'
    dif=tk.StringVar(value=dificultad)
    ttk.Label(f,text='Plantilla de conducta · '+faccion,font=('Segoe UI',11,'bold')).grid(row=0,columnspan=4,sticky='w')
    roles=[r for r in ROLES if (r=='Francotirador')==sniper]
    lista=ttk.Combobox(f,textvariable=rol,values=roles,state='readonly',width=21)
    lista.grid(row=1,column=0)
    lista.bind('<<ComboboxSelected>>',lambda ev:cargar())
    nivel=ttk.Combobox(f,textvariable=dif,values=list(DIFICULTAD),state='readonly',width=15)
    nivel.grid(row=1,column=1)
    def ajustar_punteria(event):
        d=modelo(rol.get(),dif.get())
        for k in ('precisionMin','precisionMax'): valores[k].set(d[k])
    nivel.bind('<<ComboboxSelected>>',ajustar_punteria)
    valores={}
    def cargar():
        if dif.get() not in DIFICULTAD: dif.set('Normal')
        d=modelo(rol.get(),dif.get())
        for k,v in valores.items():
            valor=d['conducta'].get(k,d.get(k,'West'))
            if k!='bando' or not v.get(): v.set(traduccion.get(valor,valor))
    ttk.Button(f,text='Cargar valores del rol',command=cargar).grid(row=1,column=2,columnspan=2,sticky='ew')
    ttk.Label(f,text='Cambiar de rol recarga el conjunto. El nivel ajusta la puntería. La facción determina las relaciones.').grid(row=2,columnspan=4,pady=6)
    traduccion={'STATIC':'Estático','WALK':'Andar','JOG':'Trotar','SPRINT':'Esprintar',
                 'RANDOM_NONSTATIC':'Movimiento variable','STANDING':'De pie','CROUCHED':'Agachado',
                 'PRONE':'Tumbado','RANDOM':'Aleatoria','Column':'Columna','File':'Fila',
                 'Vee':'En V','Wall':'En línea','InvColumn':'Columna inversa','InvFile':'Fila inversa',
                 'InvVee':'V inversa','Circle':'Círculo','CircleDot':'Círculo con centro','Star':'Estrella',
                 'StarDot':'Estrella con centro','ALL':'Todo','NONE':'Desactivado','DEFAULT':'Armas',
                 SAQUEO[3]:'Ropa, comida y vendas',SAQUEO[4]:'Armas, vendas y mejoras',
                 SAQUEO[5]:'Armas y vendas',SAQUEO[6]:'Comida y vendas'}
    inversa={v:k for k,v in traduccion.items()}
    campos={**NUM,**LISTAS,'precisionMin':('Puntería mín. (1–100)',1,100),
            'precisionMax':('Puntería máx. (1–100)',1,100),'saqueo':('Saqueo',SAQUEO)}
    if sniper: campos['bando']=('Facción del tirador',['West','East','Raiders'])
    for i,(k,spec) in enumerate(campos.items()):
        y,x=3+i//2,(i%2)*2
        ttk.Label(f,text=spec[0]).grid(row=y,column=x,sticky='w',padx=4)
        v=valores[k]=tk.StringVar()
        if len(spec)==2:
            caja=ttk.Combobox(f,textvariable=v,values=[traduccion.get(x,x) for x in spec[1]],width=21,state='readonly')
            if sniper and k in ('Speed','puesto'): caja.configure(state='disabled')
        else:
            caja=ttk.Entry(f,textvariable=v,width=21)
        caja.grid(row=y,column=x+1,sticky='ew',padx=5,pady=2)
    inicial=dif.get()
    cargar()
    dif.set(inicial)
    if actual:
        for k,v in actual.items():
            if k in valores: valores[k].set(traduccion.get(v,v))
    for k,v in zip(('precisionMin','precisionMax','saqueo'),(*precision,saqueo)):
        valores[k].set(traduccion.get(v,v))
    ttk.Label(f,text='Amenaza y ruido son límites, no detecciones garantizadas. Mantener posición fija la velocidad habitual. '
              'Flanquear sin combate viene activado. Heredar usa el valor global de Expansion. Resistencia 0 conserva el daño normal. Tiro tumbado 0 desactiva el umbral. '
              'ALL permite saqueo amplio. DEFAULT prioriza armas. NONE lo desactiva.',wraplength=675).grid(row=14,columnspan=4,sticky='w',pady=6)
    def cerrar():
        top.destroy()
        parent.grab_set()
    def guardar():
        try:
            d={}
            for k,v in valores.items():
                t=v.get().strip().replace(',','.')
                if k in NUM: d[k]=float(t)
                elif k.startswith('precision'): d[k]=int(t)
                else: d[k]=inversa.get(v.get(),v.get())
            if d['puesto']=='Mantener posición': d['Speed']='STATIC'
            r={k:d.pop(k) for k in ('precisionMin','precisionMax','saqueo')}
            if not 1<=r['precisionMin']<=r['precisionMax']<=100:
                raise ValueError('Revisa el intervalo de puntería.')
            d['rol']=rol.get()
            validar(dict(r,faccion=faccion,conducta=d))
        except ValueError as exc:
            messagebox.showerror('Comportamiento',str(exc) if 'convert' not in str(exc) and 'literal' not in str(exc) else 'Revisa los números y decimales.',parent=top)
            return
        aceptar(d,r)
        cerrar()
    def quitar():
        aceptar({}, {})
        cerrar()
    ttk.Button(f,text='Quitar conducta avanzada',command=quitar).grid(row=15,column=0)
    ttk.Button(f,text='Cancelar',command=cerrar).grid(row=15,column=2)
    ttk.Button(f,text='Aceptar valores',command=guardar).grid(row=15,column=3)
    top.protocol('WM_DELETE_WINDOW',cerrar)
