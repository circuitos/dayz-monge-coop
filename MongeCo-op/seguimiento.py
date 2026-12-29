"""Lectura acotada de contadores y cierre guiado del proceso del panel."""
import re
import tkinter as tk
from tkinter import ttk
from datetime import datetime


def extraer(texto):
    globales={}
    categorias={}
    eventos=[]
    for linea in texto.splitlines():
        m=re.search(r'Global Expansion AI count:\s*(\d+) alive,\s*(\d+) deceased',linea)
        if m:
            globales['IA vivas'],globales['Fallecidas']=m.groups()
        m=re.search(r'Global patrol count:\s*(\d+)',linea)
        if m:
            globales['Patrullas']=m[1]
        m=re.search(r'(Sniper Patrol|[\w-]+) category patrol count:\s*(\d+)',linea)
        if m:
            categorias[m[1]]=m[2]
        if '[AI ' in linea and any(s in linea for s in ('Spawning ','Despawning ','bots were wiped out')):
            eventos.append(linea[:240])
    return globales,categorias,eventos[-8:]


def informe(profile,inicio=0):
    archivos=list((profile/'ExpansionMod/Logs').glob('ExpLog_*.log'))
    for patron in ('script*.log','*.ADM'):
        archivos.extend(profile.glob(patron))
    for f in sorted(archivos,key=lambda x:x.stat().st_mtime,reverse=True):
        stat=f.stat()
        if stat.st_mtime<inicio:
            continue
        with f.open('rb') as stream:
            stream.seek(max(0,stat.st_size-1024*1024))
            datos=stream.read().decode('utf8','replace')
        g,c,e=extraer(datos)
        if not (g or c or e):
            continue
        breve=' · '.join(k+' '+v for k,v in g.items()) or 'Sin contador global'
        detalle=[f.name+' · archivo actualizado '+datetime.fromtimestamp(stat.st_mtime).strftime('%d/%m %H:%M:%S'),
                 'Últimas muestras disponibles. Cada contador puede tener una hora distinta.',breve,
                 '', 'Último recuento de patrullas por categoría']
        detalle.extend(f'{k} · {v}' for k,v in c.items())
        detalle.extend(['','Últimos eventos de aparición, retirada o bajas',*e])
        return breve,'\n'.join(detalle)
    return 'Sin muestras de IA','Sin muestras en el último MiB de los registros. Revisa AIPatrol y AIObjectPatrol en ExpansionMod/Settings/LogsSettings.json. Ausencia de datos no equivale a cero IA.'


def parada(parent,proc,reiniciar):
    top=tk.Toplevel(parent)
    top.transient(parent)
    top.title('Parada guiada · MongeCo-op')
    top.grab_set()
    marco=ttk.Frame(top,padding=16)
    marco.pack()
    texto=('1. Avisa al grupo. Que salga todo el mundo salvo el administrador.\n'
           '2. En el chat del juego escribe #login seguido de un espacio y la clave\n'
           '    passwordAdmin de MongeCo-op/serverDZ.cfg. No la pegues aquí.\n'
           '3. Envía #shutdown en otro mensaje. Espera al cierre del proceso.\n'
           'Si el servidor está vacío, entra como anfitrión para usar el chat.\n'
           'Este asistente no fuerza el cierre ni guarda credenciales.')
    ttk.Label(marco,text=texto).pack(anchor='w')
    estado=tk.StringVar()
    ttk.Label(marco,textvariable=estado,font=('Segoe UI',10,'bold')).pack(pady=8)
    def copiar():
        top.clipboard_clear()
        top.clipboard_append('#shutdown')
        copia.configure(text='Comando copiado')
    def lanzar():
        top.destroy()
        reiniciar()
    copia=ttk.Button(marco,text='Copiar #shutdown',command=copiar)
    copia.pack(side='left')
    boton=ttk.Button(marco,text='Arrancar de nuevo',command=lanzar,state='disabled')
    boton.pack(side='left')
    ttk.Button(marco,text='Volver al panel',command=top.destroy).pack(side='left')
    def observar():
        if proc is None:
            estado.set('Sin seguimiento. Verifica el cierre en el equipo anfitrión.')
        elif proc.poll() is None:
            estado.set('Esperando a que termine el proceso del servidor…')
            top.after(1000,observar)
        else:
            estado.set('Proceso terminado · código '+str(proc.returncode)+' · Revisa el registro.')
            boton.configure(state='normal')
            copia.configure(state='disabled')
    observar()
