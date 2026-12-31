"""Pruebas independientes de Steam, DayZ y el repositorio de economía."""
import json
import runpy
import sys
import tempfile
import tkinter as tk
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

INTERFAZ='--interfaz' in sys.argv
if INTERFAZ: sys.argv.remove('--interfaz')
ventana=unittest.skipUnless(INTERFAZ,'Requiere --interfaz')
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'MongeCo-op'))
import simulador as sim
import equipo
import conducta
import jugadores
import perfiles
import servermod


def widgets(root):
    for child in root.winfo_children():
        yield child
        yield from widgets(child)


class Modos(unittest.TestCase):
    def setUp(self):
        stack=ExitStack()
        self.addCleanup(stack.close)
        self.base=Path(stack.enter_context(tempfile.TemporaryDirectory(dir=ROOT)))
        stack.enter_context(patch.object(sim,'CARPETA',self.base/'Desarrollo'))
        self.bloqueados=[stack.enter_context(patch(dest,side_effect=AssertionError(dest),create=dest=='os.startfile'))
                         for dest in ('motor.detect','motor.Server.start','motor.Server.prepare',
                                      'motor.Server.apply','subprocess.Popen','socket.socket',
                                      'os.startfile','webbrowser.open')]

    def tearDown(self):
        for fn in self.bloqueados:
            fn.assert_not_called()

    def test_perfiles_y_reloj(self):
        for nivel,total in zip(sim.LEVELS,[10,21,26]):
            for equipo_inicial in equipo.SETS:
                vista=sim.simular(dict(sim.INICIO,level=nivel,gear=equipo_inicial,day='3,5'))
                self.assertIn(f'y {total} IA',vista['Resumen'])
                self.assertIn('Noche ×7',vista['Resumen'])
                self.assertEqual('MongeEquipo.json' in vista,equipo_inicial!='Vanilla')
                self.assertNotIn('password',vista['serverDZ.cfg'])
                for nombre,contenido in vista.items():
                    if nombre.endswith('.json'): json.loads(contenido)
                    if nombre.endswith('.xml'): ET.fromstring(contenido)
        self.assertFalse(sim.CARPETA.exists())

    def test_punteria_y_claux_survival_hunter(self):
        rangos={
            'Civil':(30,40), 'Superviviente':(40,60),
            'Bandido solitario':(40,60), 'Banda organizada':(40,60),
            'Mercenario':(50,70), 'Militar':(50,70), 'Guardia':(50,70),
            'Escolta':(50,70), 'Francotirador':(50,75),
        }
        for rol, esperado in rangos.items():
            self.assertEqual(conducta.ROLES[rol][:2],esperado)
        for fac, rol in perfiles.ROL_BASE.items():
            fila=perfiles.fila(fac)
            self.assertEqual((fila['precisionMin'],fila['precisionMax']),rangos[rol])
        self.assertIn(jugadores.SURVIVAL_HUNTER,jugadores.OPCIONES)
        codigo='\n'.join(jugadores.lineas({'gear':jugadores.SURVIVAL_HUNTER,'custom':{}}))
        for clase in ('Mosin9130','PUScopeOptic','Izh43Shotgun','Magnum',
                      'Ammo_762x54','Ammo_12gaPellets','Ammo_12gaSlug','Ammo_357',
                      'PressVest_Blue','HuntingJacket_Summer','WorkingBoots_Brown',
                      'Canteen','GPSReceiver','Hook','TacticalBaconCan','PowderedMilk'):
            self.assertIn('"'+clase+'"',codigo)
        self.assertEqual(codigo.count('MongeCrear(player, "TacticalBaconCan");'),2)
        self.assertIn('agua.SetQuantityMax()',codigo)
        clases=jugadores.clases_equipo(dict(gear=jugadores.SURVIVAL_HUNTER,custom={}))
        self.assertIn('MilitaryBelt',clases)
        self.assertNotIn('Hips',clases)
        self.assertNotIn('"MP5K"',codigo)

    def test_mod_servidor_pbo_integridad(self):
        import hashlib, struct
        data=servermod.empaquetar(ROOT/'MongeCo-op')
        self.assertEqual(data[-20:],hashlib.sha1(data[:-21]).digest())
        self.assertEqual(data[-21:-20],b'\0')
        offset=21
        metadata_end=data.index(b'\0\0',offset)
        metadata=data[offset:metadata_end].decode('ascii')
        self.assertIn('prefix\0'+servermod.MOD_PREFIX,metadata)
        offset=metadata_end+2
        entries=[]
        while True:
            end=data.index(b'\0',offset)
            name=data[offset:end].decode('ascii')
            offset=end+1
            vals=struct.unpack_from('<IIIII',data,offset)
            offset+=20
            if not name:
                break
            entries.append((name,vals[-1]))
        self.assertEqual([x[0] for x in entries],['config.cpp','scripts\\4_World\\MongeCoop_ExpansionNeutrality.c'])
        for name,size in entries:
            content=data[offset:offset+size]
            self.assertEqual(len(content),size)
            self.assertEqual(content,(ROOT/'MongeCo-op'/'ServidorMod'/name).read_bytes())
            offset+=size

    def test_guia_rondadora(self):
        import perfiles
        ejemplo=perfiles.importar(ROOT/'MongeCo-op/Ejemplos/Frontera-Guardias.json')
        self.assertEqual(perfiles.totales(ejemplo['ia']),(5,9,19))
        vista=sim.simular(ejemplo)
        self.assertIn('Noche ×8',vista['Resumen'])
        self.assertIn('80 min de noche',vista['Resumen'])
        self.assertIn('serverNightTimeAcceleration = 2.0;',vista['serverDZ.cfg'])
        self.assertEqual(json.loads(vista['AIPatrolSettings.json'])['LoadBalancingCategories']['Guardias_6'][0]['MaxPatrols'],1)

    def test_copias_y_rechazos(self):
        config=dict(sim.INICIO,custom={'Body':'TShirt_Green'},gear=equipo.CUSTOM,rain=False,close=False)
        nombre=sim.guardar(config)
        self.assertEqual(sim.recuperar(nombre),config)
        self.assertIn('sin atracción',sim.simular(config)['Resumen'])
        self.assertIn('120 s',sim.simular(dict(config,iman=True))['Resumen'])
        self.assertIn('desactivado',sim.simular(config)['Resumen'])
        for value in ('0','abc','65','inf','nan'):
            with self.assertRaises(ValueError): sim.guardar(dict(config,night=value))
        self.assertEqual(sim.copias(),[nombre])
        with self.assertRaises(ValueError): sim.recuperar('../rutas.json')
        (sim.CARPETA/nombre).write_text('{}')
        with self.assertRaises(ValueError): sim.recuperar(nombre)

    def test_perfil_inicio(self):
        import perfiles as pf,inicio
        d=pf.importar(pf.BASE/'Ejemplos/Inicio-interior.json')
        d['inicio']['puntos']=[[5000,6900]]
        ruta=self.base/'inicio.json'
        pf.exportar(ruta,d)
        self.assertEqual(pf.importar(ruta),d)
        self.assertEqual(sim.recuperar(sim.guardar(d)),d)
        self.assertIn('42/42',sim.simular(d)['Resumen'])
        for cambio in (dict(ventana=True),dict(distancia=0),dict(radio=501),dict(lugares=['Otra']),
                       dict(puntos=[[0,1]]),dict(puntos=[[1,1],[1,1]]),dict(lugares=[],puntos=[]),
                       dict(puntos=[['texto',22]]),dict(cuenta='local')):
            with self.assertRaises(ValueError): pf.validar(dict(d,inicio=dict(d['inicio'],**cambio)))
        with self.assertRaises(ValueError): pf.validar(dict(d,close=True))

    @ventana
    def test_hora_y_perfil_inicial(self):
        import perfiles as pf
        root=tk.Tk()
        self.addCleanup(root.destroy)
        with patch('tkinter.messagebox.showerror') as error:
            sim.panel(root,None,None)
            root.update()
            combos=[w for w in widgets(root) if w.winfo_class()=='TCombobox']
            horas=next(w for w in combos if '23:00' in w.cget('values'))
            nivel=next(w for w in combos if pf.LATENTE in w.cget('values'))
            botones={w.cget('text'):w for w in widgets(root) if w.winfo_class() in ('TButton','TCheckbutton')}
            iman=botones['Zonas imán de combate']
            self.assertEqual(nivel.get(),pf.LATENTE)
            self.assertFalse(iman.instate(['selected']))
            self.assertEqual(horas.get(),'09:00')
            self.assertEqual(len(horas.cget('values')),24)
            horas.set('00:00')
            botones['Hora fija al arrancar'].invoke()
            self.assertTrue(horas.instate(['disabled']))
            botones['Hora fija al arrancar'].invoke()
            self.assertTrue(horas.instate(['readonly','!disabled']))
            botones['Guardar ensayo'].invoke()
            self.assertEqual(sim.recuperar(sim.copias()[0])['horaInicio'],0)
            nivel.set(pf.CONTROL)
            nivel.event_generate('<<ComboboxSelected>>')
            self.assertTrue(iman.instate(['selected']))
            botones['Valores iniciales'].invoke()
            self.assertEqual(horas.get(),'09:00')
            self.assertFalse(iman.instate(['selected']))
            botones['Recuperar ensayo'].invoke()
            self.assertEqual(horas.get(),'00:00')
            error.assert_not_called()

    @ventana
    def test_perimetro(self):
        import perfiles as pf,mapa
        d=pf.importar(pf.BASE/'Ejemplos/Duo-Perimetro.json')
        vista=sim.simular(d)
        self.assertIn('09:00',vista['Resumen'])
        self.assertIn('serverTimePersistent = 0;',vista['serverDZ.cfg'])
        self.assertIn('/09/00"',vista['serverDZ.cfg'])
        self.assertIn('serverTimePersistent = 1;',sim.simular(dict(d,diurno=False))['serverDZ.cfg'])
        rt=tk.Tk()
        rt.withdraw()
        self.addCleanup(rt.destroy)
        v=mapa.Mapa(rt,pf.filas(d['level']),None,None,d['inicio'])
        v.top.update()
        self.assertEqual(len(v.cv.find_withtag('sector')),1)
        self.assertEqual(len(v.cv.find_withtag('inicio')),5)
        v.guardar()

    @ventana
    def test_mapa_humano(self):
        import inicio,mapa,opciones
        from types import SimpleNamespace
        root=tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        nivel=tk.StringVar(value='Equilibrado')
        cerca=tk.BooleanVar(value=True)
        barra=opciones.Barra(root,tk.Frame(root),nivel,None,None,tk.StringVar())
        barra.apariciones(cerca)
        botones={b.cget('text'):b for b in widgets(root) if b.winfo_class()=='TButton'}
        botones['Añadir categoría'].invoke()
        botones['Aceptar inicio'].invoke()
        self.assertFalse(cerca.get())
        self.assertEqual(len(barra.inicio['lugares']),3)
        resultado=[]
        for filas in ([],barra.filas()):
            v=mapa.Mapa(root,filas,None,None,barra.inicio,resultado.append)
            v.top.update()
            self.assertEqual(len(v.cv.find_withtag('inicio')),3)
            x,y=v.xy([6000,7000])
            v.pulsar(SimpleNamespace(x=x,y=y))
            self.assertEqual(len(v.cv.find_withtag('inicio')),4)
            self.assertEqual(v.rows,filas)
            v.guardar()
            self.assertEqual(len(resultado[-1]),1)

    @ventana
    def test_panel_aislado(self):
        ui=runpy.run_path(str(ROOT/'MongeCo-op/Panel.pyw'))
        rt=tk.Tk()
        rt.withdraw()
        self.addCleanup(rt.destroy)
        sentinel=self.base/'rutas.json'
        sentinel.write_text('[]')
        with patch.object(tk,'Tk',return_value=rt), patch.object(rt,'mainloop'), \
             patch.dict(ui['main'].__globals__,BASE=self.base), \
             patch('tkinter.messagebox.askyesno',return_value=False) as confirmar, \
             patch('tkinter.messagebox.showerror') as error, patch.dict(ui['main'].__globals__,read=self.fail):
            ui['main']()
            botones={b.cget('text'):b for b in widgets(rt) if b.winfo_class()=='TButton'}
            self.assertNotIn('Arrancar',botones)
            for nombre in ('Simular','Guardar ensayo','Valores iniciales','Recuperar ensayo','Pasar a Producción…'):
                botones[nombre].invoke()
            confirmar.assert_called_once()
            error.assert_not_called()
            self.assertEqual(len(sim.copias()),1)
            self.assertEqual(sentinel.read_text(),'[]')
            self.bloqueados[0].assert_not_called()
            with patch.dict(ui['produccion'].__globals__,detect=lambda:('','')), \
                 patch.object(rt,'wait_window') as espera, patch.object(rt,'deiconify'):
                confirmar.return_value=True
                sentinel.unlink()
                def volver(win):
                    opciones={b.cget('text'):b for b in widgets(win) if b.winfo_class()=='TButton'}
                    self.assertIn('Arrancar',opciones)
                    self.assertIn('Informes',opciones)
                    self.assertIn('Nueva partida · borrar y arrancar…',opciones)
                    self.assertIn('Parar / reiniciar · conservar partida',opciones)
                    opciones['Volver a Desarrollo'].invoke()
                espera.side_effect=volver
                botones['Pasar a Producción…'].invoke()
                espera.assert_called_once()
                self.assertFalse(espera.call_args[0][0].winfo_exists())
            botones['Personalizar equipo…'].invoke()
            self.assertTrue(any(isinstance(w,tk.Toplevel) for w in widgets(rt)))


if __name__=='__main__':
    unittest.main(verbosity=2)
