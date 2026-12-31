"""Pruebas sin juego. Pasar como argumento la ruta oficial dayzOffline.chernarusplus."""
import sys, tempfile, unittest, runpy
from pathlib import Path
from unittest.mock import patch
INTERFAZ='--interfaz' in sys.argv
if INTERFAZ: sys.argv.remove('--interfaz')
ventana=unittest.skipUnless(INTERFAZ,'Requiere --interfaz')
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'MongeCo-op'))
import motor as m
from motor import equipo as e
CE=Path(sys.argv.pop(1)).resolve()
class Pruebas(unittest.TestCase):
    def setUp(self):
        # Mantiene cortas las rutas temporales en Windows al copiar la misión CE.
        tmp=tempfile.TemporaryDirectory(dir=tempfile.gettempdir())
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)/'Program Files (x86)'/'Steam'/'steamapps'/'common'/'DayZServer'
        root.mkdir(parents=True)
        self.a=a=m.Server(root,root/'mods')
        (root/m.EXE).touch()
        a.src.mkdir(parents=True)
        for f in ('init.c','cfgweather.xml','cfgplayerspawnpoints.xml','cfggameplay.json'):
            m.shutil.copyfile(CE/f,a.src/f)
        for folder in a.mods:
            for d,f in [('addons','mod.pbo'),('keys','public.bikey')]:
                (folder/d).mkdir(parents=True)
                (folder/d/f).touch()
        stop=patch('motor.stopped')
        stop.start()
        self.addCleanup(stop.stop)
        a.prepare(m.secrets.token_hex(12),True,True)
        a.ai.parent.mkdir(parents=True)
        rows=[dict(Behaviour='ROAMING',Waypoints=[[i,0,i]],LoadBalancingCategory='Survivor') for i in range(11)]
        rows.append(dict(Behaviour='ROAMING_LOCAL',ObjectClassName='Land_Mil_Barracks1',LoadBalancingCategory='MilitaryRoaming',Waypoints=[[0,0,0]]))
        m.dump(a.ai,dict(m_Version=32,Patrols=rows,LoadBalancingCategories={}))
        folder=a.profile/'ExpansionMod/Loadouts'
        folder.mkdir(parents=True)
        for name in ('Survivor','West','Bandit'):
            m.dump(folder/(name+'Loadout.json'),dict(simulado=True))

    def test_perfiles_portables(self):
        import perfiles as pf
        import simulador as sim
        import json
        a=self.a
        carpeta=a.profile/'ExpansionMod/Loadouts'
        m.dump(carpeta/'PoliceLoadout.json',dict(simulado=True))
        m.dump(carpeta/'WestLoadout.json',dict(Sets=[dict(ClassName='WEAPON',Items=[dict(ClassName=x) for x in ('Scout','Mag_Scout_5Rnd')])]))
        m.dump(carpeta/'EastLoadout.json',dict(simulado=True))
        for path in pf.BIB.glob('*.json'):
            d=pf.importar(path)
            if d.get('mapa'):
                with self.assertRaises(ValueError): a.apply(**d)
                continue
            a.apply(**d)
            self.assertEqual(pf.diferencias(a.settings(),d),'Sin diferencias de juego.')
            instalado=m.read(a.ai)
            ejemplo=json.loads(sim.simular(d)['AIPatrolSettings.json'])
            # La misión mínima de prueba contiene menos orígenes que el mapa oficial.
            def por_categoria(item):
                tipos={}
                for fila in item['Patrols']:
                    tipos[fila['LoadBalancingCategory']]={k:v for k,v in fila.items()
                        if k not in ('Name','Waypoints','ObjectClassName')}
                return tipos,item['LoadBalancingCategories'],item['Enabled']
            self.assertEqual(por_categoria(instalado),por_categoria(ejemplo))
            reales=[p['Waypoints'][0][0] for p in m.read(a.ai)['Patrols'] if p['Behaviour']=='ROAMING']
            if d['level']==pf.ACTIVO:
                self.assertEqual(len(reales),45)
            elif reales: self.assertEqual(sorted(reales),list(range(11)))
        d=pf.importar(pf.BIB/'Frontera.json')
        a.apply(**d)
        self.assertEqual(pf.totales(d['ia']),(4,8,17))
        caps=m.read(a.ai)['LoadBalancingCategories']
        self.assertEqual(caps['Bandidos_2'][0]['MaxPatrols'],2)
        self.assertEqual(caps['Bandidos_3'][0]['MaxPatrols'],1)
        self.assertEqual(pf.importar(a.d/'ajustes.json'),d)

    def test_plantilla_insuficiente(self):
        import perfiles as pf
        import simulador as sim
        a=self.a
        original=a.ai.read_bytes()
        for ia in ([pf.fila('Raiders',12)],[pf.fila('East')],[pf.fila('West'),pf.fila('East')]):
            with self.assertRaises(ValueError):
                a.apply(**dict(sim.INICIO,level=pf.LIBRE,ia=ia))
            self.assertEqual(original,a.ai.read_bytes())
            self.assertFalse(a.copies.exists())

    def test_exportar(self):
        import perfiles as pf
        import simulador as sim
        a=self.a
        destino=a.s/'perfil.json'
        d=dict(sim.INICIO,level=pf.LIBRE,ia=[pf.fila('Mercenaries')],gear=e.CUSTOM,custom={'Body':'TShirt_Green'})
        pf.exportar(destino,d)
        self.assertEqual(pf.importar(destino),pf.validar(d))
        self.assertIn('Mercenaries',pf.diferencias(sim.INICIO,d))
        self.assertNotIn('password',destino.read_text())
        self.assertNotIn(str(a.s),destino.read_text())
        with self.assertRaises(FileExistsError): pf.exportar(destino,d)
        with self.assertRaises(ValueError): pf.exportar(a.d/'ajustes.json',d)
        m.dump(destino,sim.INICIO)
        self.assertEqual(pf.importar(destino),pf.validar(sim.INICIO))
        for bad in [dict(d,rutas='privado'),dict(d,night='inf'),dict(d,ia=[dict(d['ia'][0],kit='../Viaje')]),
                    dict(d,ia=[dict(d['ia'][0],desde=2001)]),dict(d,ia=[dict(d['ia'][0],max=0)]),
                    dict(d,ia=[dict(d['ia'][0],prob=120)]),dict(d,ia=[dict(d['ia'][0],grupos=True)])]:
            m.dump(destino,bad)
            with self.assertRaises(ValueError): pf.importar(destino)

    def test_registros(self):
        import seguimiento as sg
        perfil=self.a.profile
        self.assertIn('Sin muestras',sg.informe(perfil)[0])
        f=perfil/'ExpansionMod/Logs/ExpLog_prueba.log'
        f.parent.mkdir()
        f.write_text("""[AI Patrol 001] Global patrol count: 2
[AI Patrol 002] Global patrol count: 3
[AI Object Patrol 002] Global Expansion AI count: 5 alive, 2 deceased
[AI Patrol 002] Bandidos_2 category patrol count: 1
[AI Patrol 002] Spawning 1 Bandidos_2 bots at XYZ""")
        a,b=sg.informe(perfil)
        self.assertIn('IA vivas 5',a)
        self.assertIn('Patrullas 3',a)
        self.assertIn('Bandidos_2 · 1',b)
        self.assertIn('Spawning',b)
        self.assertIn('Sin muestras',sg.informe(perfil,f.stat().st_mtime+1)[0])

    @ventana
    def test_editor_ia(self):
        import tkinter as tk
        import opciones,perfiles as pf,seguimiento
        from pruebas_modos import widgets
        root=tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        errores=[]
        root.report_callback_exception=lambda t,v,tb: errores.append(v)
        resultado=[]
        opciones.editor(root,pf.filas('Equilibrado'),resultado.append)
        root.update_idletasks()
        def botones():
            return {b.cget('text'):b for b in widgets(root) if b.winfo_class()=='TButton'}
        with patch('tkinter.messagebox.showerror') as err:
            combos=[w for w in widgets(root) if w.winfo_class()=='TCombobox']
            combos[1].set('ROAMING_LOCAL')
            combos[0].set(pf.SNIPER_ROLE)
            combos[0].event_generate('<<ComboboxSelected>>')
            self.assertEqual(combos[1].get(),'ROAMING')
            self.assertTrue(combos[1].instate(['disabled']))
            botones()['Añadir fila'].invoke()
            botones()['Aceptar lista'].invoke()
            self.assertEqual(resultado[0][-1]['max'],1)
            self.assertEqual(len(resultado[0]),4)
            opciones.editor(root,pf.filas(pf.LATENTE),resultado.append)
            root.update_idletasks()
            recarga=next(w for w in widgets(root) if w.winfo_class()=='TCheckbutton'
                         and w.cget('text')=='Recarga ilimitada contra infectados')
            self.assertTrue(recarga.instate(['selected']))
            recarga.invoke()
            botones()['Actualizar fila'].invoke()
            botones()['Aceptar lista'].invoke()
            self.assertFalse(resultado[-1][0]['recargaInfectados'])
            self.assertTrue(resultado[-1][1]['recargaInfectados'])
            err.assert_not_called()
        class Proceso:
            returncode=0
            def poll(self): return self.returncode
        seguimiento.parada(root,Proceso(),lambda:resultado.append('reinicio simulado'))
        botones()['Arrancar de nuevo'].invoke()
        self.assertEqual(resultado[-1],'reinicio simulado')
        self.assertFalse(errores,errores)

    @ventana
    def test_panel_importacion(self):
        import tkinter as tk
        import perfiles as pf
        from pruebas_modos import widgets
        ui=runpy.run_path(str(ROOT/'MongeCo-op/Panel.pyw'))
        rt=tk.Tk()
        rt.withdraw()
        self.addCleanup(rt.destroy)
        errores=[]
        rt.report_callback_exception=lambda t,v,tb: errores.append(v)
        def boton(root,title):
            return next(b for b in widgets(root) if b.winfo_class()=='TButton' and b.cget('text')==title)
        perfil=str(pf.BIB/'Frontera.json')
        destino=self.a.s/'prueba.json'
        with patch.dict(ui['main'].__globals__,BASE=self.a.s,detect=lambda:(str(self.a.s),str(self.a.mods[0].parent))), patch('tkinter.filedialog.askopenfilename',return_value=perfil), patch('tkinter.filedialog.asksaveasfilename',return_value=str(destino)), patch('tkinter.messagebox.showerror') as error, patch('tkinter.messagebox.askyesno',return_value=True), patch.object(tk,'Tk',return_value=rt), patch.object(rt,'mainloop'), patch.object(rt,'deiconify'):
            ui['main']()
            boton(rt,'Importar…').invoke()
            boton(rt,'Exportar…').invoke()
            self.assertEqual(pf.importar(destino),pf.importar(perfil))
            def anfitrion(win):
                with patch('opciones.mostrar') as ver:
                    boton(win,'Comparar…').invoke()
                    self.assertIn('Mercenaries',ver.call_args[0][2])
                boton(win,'Importar…').invoke()
                self.assertFalse(self.a.original.exists())
                with patch('opciones.confirmar',return_value=True):
                    boton(win,'3   Aplicar').invoke()
                boton(win,'Volver a Desarrollo').invoke()
            with patch.object(rt,'wait_window',side_effect=anfitrion):
                boton(rt,'Pasar a Producción…').invoke()
            self.assertFalse(errores,errores)
            error.assert_not_called()
            self.assertEqual(self.a.settings(),pf.importar(perfil))

    @ventana
    def test_mapa_interactivo(self):
        import tkinter as tk
        import mapa,perfiles as pf
        from types import SimpleNamespace
        root=tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        errores=[]
        root.report_callback_exception=lambda t,v,tb:errores.append(v)
        salida=[]
        rows=pf.filas('Equilibrado')
        v=mapa.Mapa(root,rows,salida.append)
        root.update_idletasks()
        self.assertEqual(len(v.pts[2]),31)
        self.assertGreaterEqual(len(v.pts[0]),3)
        sendero=v.capa.get()=='Senderismo'
        self.assertEqual((v.im.width(),v.im.height()),(450,421) if sendero else (512,512))
        v.escala(1)
        self.assertEqual(v.size,900 if sendero else 1024)
        v.capa.set('Vista aérea')
        v.cambiar_capa()
        self.assertEqual(v.size,1024)
        self.assertEqual(mapa.metros(*mapa.pixel([6090,7010],v.size),v.size),[6090,7010])
        v.escala(-1)
        with patch('tkinter.messagebox.askyesno',return_value=True),patch('tkinter.messagebox.showwarning') as alerta:
            def raton(x,z):
                a,b=v.xy([x,z])
                return SimpleNamespace(x=a-v.cv.canvasx(0),y=b-v.cv.canvasy(0))
            v.pulsar(raton(4050,8100))
            v.soltar(raton(4050,8100))
            self.assertIn([4050,8100],v.rows[0]['puntos'])
            v.pulsar(raton(4050,8100))
            v.soltar(raton(4680,8400))
            self.assertIn([4680,8400],v.rows[0]['puntos'])
            v.deshacer()
            self.assertIn([4050,8100],v.rows[0]['puntos'])
            v.combo.current(2)
            v.cambiar()
            v.nuevo()
            v.modificar([4500,9500],True)
            v.modificar([5600,6500],True)
            v.guardar()
            alerta.assert_not_called()
        self.assertFalse(errores,errores)
        self.assertNotIn('puntos',rows[0])
        self.assertEqual(len(salida[0][2]['puntos']),2)

    def test_mapa_perfil_real_simulado(self):
        import mapa,perfiles as pf,simulador as sim
        a=self.a
        obj,edif,_=mapa.fuentes(a)
        rows=pf.filas('Equilibrado')
        rows[0]['puntos']=[[5000,7100],[6000,6200],[4100,3500]]
        rows[2]['puntos']=[[4500,9500],[5600,6500]]
        destino=a.s/'mapa.json'
        pf.exportar(destino,dict(sim.INICIO,ia=rows,level=pf.LIBRE))
        data=pf.importar(destino)
        self.assertEqual(data['ia'],rows)
        a.apply(**data)
        ai=m.read(a.ai)
        self.assertEqual(a.settings()['ia'],rows)
        self.assertEqual(mapa.candidatos(rows,obj,edif)[0],rows[0]['puntos'])
        self.assertEqual(ai['LoadBalancingCategories']['Global'][0]['MaxPatrols'],8)
        west=[x for x in ai['Patrols'] if x['Faction']=='West']
        self.assertEqual([x['Waypoints'] for x in west],[[[4500,0,9500]],[[5600,0,6500]]])
        self.assertTrue(all(not x['ObjectClassName'] and x['Behaviour']=='ROAMING_LOCAL' for x in west))
        self.assertEqual(m.read(a.original),obj)
        a.apply('Equilibrado',True,True)
        self.assertTrue(any(x.get('ObjectClassName') for x in m.read(a.ai)['Patrols']))

    def test_mapa_validacion(self):
        import mapa,perfiles as pf
        for pt in ([1,1],[15359,15359],[3502,2801]):
            self.assertEqual(mapa.metros(*mapa.pixel(pt,2048),2048),pt)
        for pts in ([],[[100,0]],[[10,15360]],[[1,1],[1,1]],[[20,False]],[[5,4,3]]):
            with self.assertRaises(ValueError):
                pf.filas(pf.LIBRE,[dict(pf.fila('Raiders'),puntos=pts)])
        obj,edif,_=mapa.fuentes()
        obj['Patrols'][0]['Waypoints']=['7777 0 8888']
        r=[dict(pf.fila('Raiders'),puntos=[[1240,8800]])]
        self.assertEqual(pf.patrullas(obj,pf.LIBRE,r)['Patrols'][0]['Waypoints'],['1240 0 8800'])

    def test_arranque(self):
        a=self.a
        before=a.cfg.read_bytes()
        with patch('motor.subprocess.Popen') as launch:
            a.start()
            args,kwargs=launch.call_args
            self.assertEqual(kwargs['cwd'],a.s)
            cfg='-config='+str(a.cfg.resolve())
            self.assertEqual([x for x in args[0] if x.startswith('-config=')],[cfg])
            self.assertIn('"'+cfg+'"',m.subprocess.list2cmdline(args[0]))
            self.assertIn('-profiles=MongeCo-op/Perfil',args[0])
            self.assertEqual(before,a.cfg.read_bytes())
            a.cfg.write_bytes(b'')
            with self.assertRaises(ValueError): a.start()
            a.cfg.unlink()
            with self.assertRaises(ValueError): a.start()
            launch.assert_called_once()

    def test_perfiles(self):
        a=self.a
        f='cfgplayerspawnpoints.xml'
        self.assertEqual((a.m/f).read_bytes(),(CE/f).read_bytes())
        for level,count,total in zip(m.LEVELS,[4,8,10],[10,21,26]):
            a.apply(level,True,True)
            obj=m.read(a.ai)
            cats=obj['LoadBalancingCategories']
            self.assertEqual(cats['Global'][0]['MaxPatrols'],count)
            sizes={row['LoadBalancingCategory']:row['NumberOfAIMax'] for row in obj['Patrols']}
            self.assertEqual(sum(sizes[c]*cats[c][0]['MaxPatrols'] for c in sizes),total)
            pts=[str(p['Waypoints']) for p in obj['Patrols'] if p['Behaviour']=='ROAMING']
            self.assertEqual(len(set(pts)),11)
        xml=m.ET.parse(a.m/f)
        self.assertEqual(xml.findtext('fresh/group_params/lifetime'),'300')
        self.assertEqual(len(xml.findall('fresh/generator_posbubbles/group/pos')),11)
        self.assertEqual(m.ET.parse(a.m/'cfgweather.xml').find('rain/limits').get('max'),'0.8')
        a.apply(level,False,False)
        self.assertEqual((a.m/f).read_bytes(),(CE/f).read_bytes())

    def test_lobos_114(self):
        import jugadores as j, re
        for g in (j.DMR,j.VSD,j.CQC):
            lineas=j.lineas(dict(gear=g,custom={}))
            codigo='\n'.join(lineas)
            for x in ('AssaultBag_Green','Mich2001Helmet','EpoxyPutty','GPSReceiver','Compass','BandageDressing','HuntingKnife'):
                self.assertIn('"'+x+'"',codigo)
            self.assertEqual(lineas.count('MongeCrear(player, "Battery9V");'),1)
            self.assertNotIn('HuntingBag',codigo)
            self.assertNotIn('BeanieHat_Green',codigo)
            clases=set(re.findall(r'"([A-Za-z0-9_]+)"',codigo))-{'Vest','Back'}
            for destino in (CE,CE.parent/'dayzOffline.enoch'):
                if (destino/'db/types.xml').is_file():
                    self.assertFalse(clases-set(e.catalog(destino)))
        for x in ('Aug','ACOGOptic_6x','M4_Suppressor','UMP45','M68Optic','PistolSuppressor'):
            self.assertEqual(codigo.count('"'+x+'"'),1)
        self.assertIn('MongeCrear(punto, "Battery9V", true)',codigo)
        self.assertIn('MongeCargar(pieza, "Mag_STANAG_60Rnd")',codigo)
        self.assertIn('MongeCargar(pieza, "Mag_UMP_25Rnd")',codigo)
        for x,n in [('Mag_STANAG_30Rnd',2),('Mag_STANAG_60Rnd',1),('Mag_UMP_25Rnd',3),
                    ('Ammo_556x45',2),('Ammo_45ACP',2),('FNX45',0),('Mag_SVD',0),('Mag_M14',0)]:
            self.assertEqual(codigo.count(x),n,x)

    def test_cqc_portable(self):
        import perfiles as pf, jugadores as j,simulador
        a=self.a
        (a.m/'db').mkdir()
        m.shutil.copyfile(CE/'db/types.xml',a.m/'db/types.xml')
        for nombre,plaza in [('Alex-CQC','Anfitrión'),('Duo-CQC','Invitado 1')]:
            d=pf.importar(pf.BASE/'Ejemplos'/(nombre+'.json'))
            self.assertEqual(d['jugadores'][plaza]['gear'],j.CQC)
            if plaza=='Invitado 1': self.assertEqual(d['jugadores']['Anfitrión']['gear'],j.CLAUX)
            self.assertIn('CQC',simulador.simular(d)['Resumen'])
            ids={k:str(76561197960265729+i) for i,k in enumerate(d['jugadores'])}
            a.apply(**dict(d,level='Equilibrado'),cuentas=ids)
            path=a.s/(nombre+'.json')
            pf.exportar(path,a.settings())
            self.assertEqual(m.read(path)['formato'],'MongeCo-op/1.14')
            self.assertEqual(pf.importar(path),a.settings())
            for uid in ids.values(): self.assertNotIn(uid,path.read_text('utf8'))
            self.assertIn('"UMP45"',(a.m/'init.c').read_text('utf8'))

    def test_atajos_nacimiento(self):
        import perfiles as pf
        a=self.a
        mision=a.m/'init.c'
        base=mision.read_bytes()
        for gear in [e.VANILLA,'Cazador']:
            a.apply('A medida',True,True,gear=gear,ia=[])
            codigo=mision.read_text('utf8')
            self.assertEqual(codigo.count('override PlayerBase OnClientNewEvent'),1)
            self.assertLess(codigo.index('super.OnClientNewEvent'),codigo.index('MongeAtajos(humano)'))
            for texto in ('!humano.IsAI()', 'GetQuickBarSize()', 'SetQuickBarEntityShortcut(elegido, i)', 'tecla - 1'):
                self.assertIn(texto,codigo)
            for i,tipo in enumerate(('Knife','UMP45_Base','Weapon_Base','BandageDressing','Compass','GPSReceiver','Zagorky','Canteen'),1):
                self.assertRegex(codigo,tipo+r'[^\n]*\n\s+return '+str(i)+';')
            self.assertNotIn('OnClientReadyEvent',codigo)
            self.assertFalse(a.mision_pendiente())
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True,atajos=1)
        a.apply('A medida',True,True,ia=[],atajos=False)
        self.assertEqual(mision.read_bytes(),base)
        path=a.s/'barra.json'
        pf.exportar(path,a.settings())
        self.assertFalse(pf.importar(path)['atajos'])

    def test_plazas(self):
        import jugadores as j, perfiles as pf, simulador
        a=self.a
        (a.m/'db').mkdir()
        m.shutil.copyfile(CE/'db/types.xml',a.m/'db/types.xml')
        mision=a.m/'init.c'
        original=mision.read_bytes()
        cuentas={k:str(76561197960265729+i) for i,k in enumerate(j.PLAZAS[:2])}
        d=pf.importar(ROOT/'MongeCo-op/Ejemplos/Lobo-Solitario.json')
        d['jugadores']['Anfitrión']=dict(gear='Senderista',custom={})
        self.assertIn('Lobo Solitario',simulador.simular(d)['Resumen'])
        a.apply(**d,cuentas=cuentas)
        texto=mision.read_text(encoding='utf8')
        for x in [*cuentas.values(),'SVD','FNX45','PSO11Optic','AK_Suppressor','ImprovisedSuppressor','GPSReceiver','Honey','TaloonBag_Green','"Compass"']:
            self.assertIn(x,texto)
        self.assertEqual(texto.count('"Mag_SVD_10Rnd"'),3)
        self.assertEqual(texto.count('"Ammo_45ACP", false, 25'),2)
        self.assertNotIn('spawnGearPresetFiles',m.read(a.m/'cfggameplay.json')['PlayerData'])
        ruta=a.s/'perfil.json'
        pf.exportar(ruta,a.settings())
        self.assertEqual(pf.importar(ruta),d)
        for uid in cuentas.values(): self.assertNotIn(uid,ruta.read_text('utf8'))
        d['jugadores']['Invitado 1']['gear']=j.DMR
        self.assertIn('Invitado 1',pf.diferencias(a.settings(),d))
        a.apply(**d)
        texto=mision.read_text(encoding='utf8')
        self.assertIn('M14',texto)
        self.assertNotIn('AK_Suppressor',texto)
        self.assertEqual(texto.count('void MongeCargar'),1)
        a.apply('Equilibrado',True,True,gear='Cazador',botin=False)
        self.assertNotIn('MongeKit',mision.read_text('utf8'))
        a.apply('A medida',True,True,gear='Cazador',ia=[],atajos=False)
        self.assertEqual(mision.read_bytes(),original)
        self.assertEqual(a.cuentas(),cuentas)
        self.assertEqual(m.read(a.m/'cfggameplay.json')['PlayerData']['spawnGearPresetFiles'],['MongeEquipo.json'])

    def test_plazas_rechazos(self):
        import jugadores as j, perfiles as pf
        a=self.a
        d=pf.importar(ROOT/'MongeCo-op/Ejemplos/Lobo-Solitario.json')
        p=a.m/'init.c'
        id1=str(76561197960265729)
        for ids in [{},{'Invitado 1':'1"'},{'Invitado 1':id1,'Anfitrión':id1}]:
            with self.assertRaises(ValueError): a.apply(**d,cuentas=ids)
        p.write_bytes(b'otra mision')
        with self.assertRaises(ValueError): a.apply(**d,cuentas={'Invitado 1':id1})
        self.assertEqual(p.read_bytes(),b'otra mision')
        d['jugadores']['Invitado 1']['id']=id1
        with self.assertRaises(ValueError): pf.validar(d)

    def test_plazas_personalizadas(self):
        import jugadores as j, perfiles as pf
        a=self.a
        (a.m/'db').mkdir()
        m.shutil.copyfile(CE/'db/types.xml',a.m/'db/types.xml')
        plazas={'Anfitrión':dict(gear=e.CUSTOM,custom={'Body':'TShirt_Green'}),'Invitado 1':dict(gear=e.VANILLA,custom={})}
        cuentas={k:str(76561197960265729+i) for i,k in enumerate(plazas)}
        p=a.m/'init.c'
        a.apply('Equilibrado',True,True,gear='Sanitario',jugadores=plazas,cuentas=cuentas)
        t=p.read_text('utf8')
        for x in ['TShirt_Green','ParamedicJacket_Blue','mongeId = "";']:
            self.assertIn(x,t)
        p.write_bytes(b'cambio manual')
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True)
        self.assertEqual(p.read_bytes(),b'cambio manual')

    @ventana
    def test_editor_jugadores(self):
        import jugadores as j, tkinter as tk
        from types import SimpleNamespace
        root=tk.Tk()
        root.withdraw()
        try:
            barra=SimpleNamespace(jugadores={},estado=tk.StringVar())
            j.editor(root,barra,None)
            top=root.winfo_children()[0]
            widgets=top.winfo_children()[0].winfo_children()
            combos=[x for x in widgets if x.winfo_class()=='TCombobox']
            self.assertEqual(len(combos),5)
            self.assertIn(j.CLAUX_AK,combos[0].cget('values'))
            combos[0].set(j.CLAUX_AK)
            combos[1].set(j.VSD)
            next(x for x in widgets if x.winfo_class()=='TButton' and x.cget('text')=='Aceptar asignaciones').invoke()
            self.assertEqual(barra.jugadores['Anfitrión']['gear'],j.CLAUX_AK)
            self.assertEqual(barra.jugadores['Invitado 1']['gear'],j.VSD)
        finally: root.destroy()

    def test_francotiradores(self):
        import perfiles as pf, mapa, simulador
        a=self.a
        rol=pf.fila(pf.SNIPER_ROLE,2)
        filas=pf.filas('Equilibrado')+[rol]
        with self.assertRaises(ValueError): pf.filas(pf.LIBRE,[rol,rol])
        with self.assertRaises(ValueError): pf.filas(pf.LIBRE,[dict(rol,ruta='ROAMING_LOCAL')])
        with self.assertRaises(ValueError): a.apply(pf.LIBRE,True,True,ia=filas)
        west=a.profile/'ExpansionMod/Loadouts/WestLoadout.json'
        m.dump(west,dict(Sets=[dict(ClassName='WEAPON',Items=[dict(ClassName=x) for x in ('Scout','Mag_Scout_5Rnd')]),dict(ClassName='WEAPON')]))
        a.apply(pf.LIBRE,True,True,ia=filas)
        datos=m.read(a.ai)
        self.assertEqual(len(m.read(west.with_name(pf.SNIPER_LOADOUT+'.json'))['Sets']),1)
        self.assertEqual(datos['LoadBalancingCategories']['Global'][0]['MaxPatrols'],10)
        for p in datos['Patrols'][-2:]:
            self.assertEqual((p['Behaviour'],p['DefaultStance'],p['Faction'],p['NumberOfAIMax']),('HALT','PRONE','West',1))
            self.assertEqual(len(p['Waypoints']),11)
        rol['puntos']=[[5000,7100],[6000,8000],[1000,9000]]
        self.assertEqual(mapa.candidatos(filas,m.read(a.original),{})[-1],rol['puntos'])
        a.apply(pf.LIBRE,True,True,ia=filas)
        p,q=m.read(a.ai)['Patrols'][-2:]
        self.assertFalse(any(pt in q['Waypoints'] for pt in p['Waypoints']))
        self.assertIn('Sniper Patrol',simulador.simular(a.settings())['Resumen'])

    def test_sector(self):
        import perfiles as pf,mapa,math,xml.etree.ElementTree as ET
        obj,edif,_=mapa.fuentes()
        eventos={(round(float(p.get('x'))),round(float(p.get('z'))))
                 for p in ET.parse(CE/'cfgeventspawns.xml').iter('pos') if p.get('x') and p.get('z')}
        for nivel,grupos,ia in [(pf.CONTROL,15,28),(pf.PERIMETRO,20,40)]:
            rows=pf.filas(nivel)
            self.assertEqual(pf.totales(rows),(6,grupos,ia))
            salida=pf.patrullas(obj,nivel)
            self.assertEqual(salida,pf.patrullas(obj,pf.LIBRE,rows))
            self.assertEqual(salida['LoadBalancingCategories']['Global'][0]['MaxPatrols'],grupos)
            puntos=set()
            for p in salida['Patrols']:
                self.assertIn(p['Behaviour'],('ROAMING_LOCAL','HALT'))
                self.assertFalse(p['ObjectClassName'])
                self.assertEqual((p['Persist'],p['CanBeTriggeredByAI'],p['MaxSpreadRadius']),(0,0,0))
                for x,y,z in p['Waypoints']:
                    self.assertIn((x,z),eventos)
                    self.assertLessEqual(math.dist(pf.NWAF,(x,z)),pf.RADIO)
                    self.assertTrue(all(math.dist((x,z),q)>=300 for q in puntos))
                    puntos.add((x,z))
            self.assertEqual(len(puntos),34)
            pts=mapa.candidatos(rows,obj,edif)
            self.assertEqual(mapa.en_rango((13000,4000),rows,pts),0)
            malla=[(x,z) for x in range(2050,7051,100) for z in range(7800,12801,100)
                   if math.dist((x,z),pf.NWAF)<=pf.RADIO]
            self.assertEqual(len(malla),1961)
            self.assertGreater(min(mapa.en_rango(q,rows,pts) for q in malla),0)
            for pt in pf.inicio.centros(pf.importar(pf.BASE/'Ejemplos/Duo-Perimetro.json')['inicio']):
                self.assertGreaterEqual(mapa.en_rango(pt,rows,pts),6)
                self.assertEqual(mapa.riesgo(pt,150,rows,pts),1)

    def test_ritmo_y_flanqueo(self):
        import perfiles as pf,conducta,mapa
        for nivel in [*pf.NIVELES,pf.DENSA,pf.SWAROG]:
            filas=pf.filas(nivel)
            nombre='Livonia' if nivel in (pf.DENSA,pf.SWAROG) else None
            for r in filas:
                fijo=r['faccion']==pf.SNIPER_ROLE
                if nivel==pf.LATENTE:
                    self.assertEqual(r['espera'],180)
                    self.assertIn(r['reaparicion'],(900,1200,1500))
                else:
                    self.assertLessEqual(r['espera'],45)
                    self.assertLessEqual(r['reaparicion'],180 if fijo else 45)
            obj,_,_=mapa.fuentes(mapa=nombre)
            for p in pf.patrullas(obj,nivel,mapa=nombre)['Patrols']:
                self.assertEqual(p['EnableFlankingOutsideCombat'],-1 if p['Behaviour']=='HALT' and p['NumberOfAIMax']==1 else 1)
        ruidos={r['conducta']['NoiseInvestigationDistanceLimit'] for r in pf.filas(pf.PERIMETRO) if r['faccion'] in ('West','East','Raiders','Mercenaries')}
        self.assertEqual(ruidos,{180,270,310,360})

    def test_script_patrullas(self):
        import re
        codigo=(ROOT/'MongeCo-op/botin.c').read_text('utf8')
        self.assertEqual(codigo.count('{'),codigo.count('}'))
        self.assertEqual(codigo.count('('),codigo.count(')'))
        # Enforce comparte el ámbito de los bucles de una función. Se evita repetir nombres.
        for cuerpo in re.split(r'\n    (?=[A-Za-z].*\)\n    \{)',codigo)[1:]:
            nombres=re.findall(r'\b(?:int|float|bool|vector|string|eAIBase|eAIGroup|EntityAI|ItemBase|Man) ([a-zA-Z_]+)\s*(?:=|;|:)',cuerpo)
            self.assertEqual(len(nombres),len(set(nombres)),nombres)
        relevo=codigo[codigo.index('void MongeRelevo'):codigo.index('void MongeLimpiar')]
        self.assertIn('grupo.Count() > 0',relevo)
        self.assertNotIn('ObjectDelete',relevo)

    @unittest.skipUnless((CE.parent/'dayzOffline.enoch/init.c').is_file(),'Requiere dayzOffline.enoch junto a Chernarus')
    def test_livonia(self):
        import perfiles as pf,mapa,mapas,math,json,jugadores as j,inicio,xml.etree.ElementTree as ET
        import informes,simulador
        LV=CE.parent/'dayzOffline.enoch'
        ch=self.a
        a=m.Server(ch.s,ch.mods[0].parent,'Livonia')
        with self.assertRaises(ValueError): a.validate()
        a.src.mkdir(parents=True)
        for f in ('init.c','cfgweather.xml','cfgplayerspawnpoints.xml','cfggameplay.json'):
            m.shutil.copyfile(LV/f,a.src/f)
        antes={p:p.read_bytes() for raiz in (ch.m,ch.d) for p in raiz.rglob('*') if p.is_file()}
        ids={k:str(76561197960265729+i) for i,k in enumerate(j.PLAZAS[:2])}
        m.dump(ch.d/'identidades.json',ids)
        a.prepare(m.secrets.token_hex(12),True,True)
        (ch.d/'identidades.json').unlink()
        self.assertEqual(a.cuentas(),ids)
        cfg=a.cfg.read_text('utf8')
        self.assertIn('template = "MongeCo-op.enoch"',cfg)
        self.assertTrue(a.reloj_coincide(True))
        self.assertIn('2011/07/17/09/00',cfg)
        self.assertEqual((a.settings()['mapa'],a.settings()['level']),('Livonia',pf.DENSA))
        (a.m/'db').mkdir()
        m.shutil.copyfile(LV/'db/types.xml',a.m/'db/types.xml')
        obj,edif,_=mapa.fuentes(mapa='Livonia')
        a.ai.parent.mkdir(parents=True)
        m.dump(a.ai,obj)
        folder=a.profile/'ExpansionMod/Loadouts'
        folder.mkdir(parents=True)
        for kit in ('Survivor','Bandit','East','Police'): m.dump(folder/(kit+'Loadout.json'),dict(simulado=True))
        m.dump(folder/'WestLoadout.json',dict(Sets=[dict(ClassName='WEAPON',Items=[dict(ClassName=x) for x in ('Scout','Mag_Scout_5Rnd')])]))
        d=pf.importar(pf.BASE/'Ejemplos/Duo-Livonia.json')
        self.assertIn('Swarog',simulador.simular(d)['Resumen'])
        a.apply(**d,cuentas=ids)
        codigo=(a.m/'init.c').read_text('utf8')
        self.assertNotIn('15360',codigo)
        self.assertIn('p[0] > 12795',codigo)
        self.assertIn('Vector(5030, 0, 2135)',codigo)
        self.assertEqual(a.settings(),d)
        self.assertFalse(a.mision_pendiente())
        with self.assertRaises(ValueError): ch.apply(**d,cuentas=ids)
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True)
        for mal in (dict(d,level=pf.ACTIVO),dict(d,mapa='Sakhal'),dict(d,mapa=[]),dict(d,level=pf.PERIMETRO)):
            with self.assertRaises(ValueError): pf.validar(mal)
        with self.assertRaises(ValueError): pf.filas(pf.LIBRE,[dict(pf.fila('Raiders'),puntos=[[13000,50]])],'Livonia')
        for nivel in [n for n in pf.POR_MAPA['Livonia']]:
            a.apply(nivel,True,True,mapa='Livonia')
        with patch('motor.subprocess.Popen') as launch:
            a.start()
            self.assertIn('-profiles=MongeCo-op-Livonia/Perfil',launch.call_args[0][0])
        (a.m/'storage_1').mkdir()
        (a.m/'storage_1/players.db').write_bytes(b'livonia')
        copia=a.nueva_partida()
        a.restore(copia)
        self.assertTrue((a.m/'storage_1/players.db').exists())
        self.assertNotEqual(informes.carpeta(a),informes.carpeta(ch))
        self.assertEqual(antes,{p:p.read_bytes() for raiz in (ch.m,ch.d) for p in raiz.rglob('*') if p.is_file()})
        # Geometría contra los datos oficiales y las áreas contaminadas fijas.
        t=mapas.terreno('Livonia')
        eventos={(round(float(p.get('x'))),round(float(p.get('z')))) for p in ET.parse(LV/'cfgeventspawns.xml').iter('pos') if p.get('x')}
        edificios={(round(float(p.get('pos').split()[0])),round(float(p.get('pos').split()[2]))) for p in ET.parse(LV/'mapgrouppos.xml').getroot()}
        gas=[tuple(map(float,x)) for x in m.re.findall(r'"Pos":\s*\[\s*([\d.]+),\s*[\d.-]+,\s*([\d.]+)\s*\],\s*"Radius":\s*([\d.]+)',(LV/'cfgEffectArea.json').read_text())]
        self.assertEqual(len(gas),8)
        limpio=lambda p,margen:all(math.dist(p,g[:2])>g[2]+margen for g in gas)
        for nivel in (pf.DENSA,pf.SWAROG):
            for r in pf.filas(nivel):
                for p in map(tuple,r['puntos']):
                    self.assertIn(p,eventos)
                    self.assertTrue(limpio(p,50),p)
                    if nivel==pf.SWAROG: self.assertLessEqual(math.dist(p,t.foco),pf.RADIO)
        for v in t.catalogo.values():
            self.assertIn(tuple(v['centro']),edificios)
            self.assertTrue(limpio(v['centro'],150))
        for p in t.imanes(): self.assertTrue(limpio(p,200),p)
        rows=pf.filas(pf.SWAROG)
        pts=[r['puntos'] for r in rows]
        malla=[(x,z) for x in range(2850,7851,100) for z in range(500,5501,100) if math.dist((x,z),t.foco)<=pf.RADIO]
        self.assertGreater(min(mapa.en_rango(q,rows,pts) for q in malla),0)
        for p in inicio.centros(d['inicio'],'Livonia'):
            self.assertEqual(mapa.riesgo(p,150,rows,pts),1)
            self.assertGreaterEqual(mapa.en_rango(p,rows,pts),5)

    @ventana
    def test_livonia_interfaz(self):
        import tkinter as tk,simulador,mapa,perfiles as pf
        from pruebas_modos import widgets
        root=tk.Tk()
        self.addCleanup(root.destroy)
        errores=[]
        root.report_callback_exception=lambda t,v,tb:errores.append(v)
        with patch('tkinter.messagebox.showerror') as error:
            simulador.panel(root,None,None)
            combos=[w for w in widgets(root) if w.winfo_class()=='TCombobox']
            c=next(x for x in combos if 'Livonia' in x.cget('values'))
            c.set('Livonia')
            c.event_generate('<<ComboboxSelected>>')
            root.update()
            nivel=next(x for x in combos if pf.DENSA in x.cget('values'))
            self.assertNotIn(pf.ACTIVO,nivel.cget('values'))
            nivel.set(pf.SWAROG)
            next(b for b in widgets(root) if b.winfo_class()=='TButton' and b.cget('text')=='Simular').invoke()
            texto=next(w for w in widgets(root) if w.winfo_class()=='Text').get('1.0','end')
            self.assertIn('Livonia · Perímetro de Swarog',texto)
            error.assert_not_called()
        v=mapa.Mapa(root,pf.filas(pf.SWAROG),None,mapa='Livonia')
        root.update()
        self.assertEqual(mapa.metros(*mapa.pixel([5030,2135],v.size,v.lado),v.size,v.lado),[5030,2135])
        self.assertTrue(v.cv.find_withtag('sector'))
        self.assertIn('Livonia',v.top.title())
        v.top.destroy()
        self.assertFalse(errores,errores)

    @ventana
    def test_produccion_cambia_mapa(self):
        import tkinter as tk,perfiles as pf
        from pruebas_modos import widgets
        ui=runpy.run_path(str(ROOT/'MongeCo-op/Panel.pyw'))
        root=tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        errores=[]
        root.report_callback_exception=lambda t,v,tb:errores.append(v)
        rutas=self.a.s/'rutas.json'
        m.dump(rutas,[str(self.a.s),str(self.a.mods[0].parent)])
        with patch.dict(ui['main'].__globals__,BASE=self.a.s),patch('tkinter.messagebox.showerror') as error,patch('tkinter.messagebox.askyesno',return_value=True):
            win=tk.Toplevel(root)
            ui['produccion'](win)
            root.update()
            combos=[w for w in widgets(win) if w.winfo_class()=='TCombobox']
            mapa=next(c for c in combos if 'Livonia' in c.cget('values'))
            nivel=next(c for c in combos if pf.PERIMETRO in c.cget('values'))
            self.assertEqual((mapa.get(),nivel.get()),('Chernarus',pf.LATENTE))
            horas=next(c for c in combos if '23:00' in c.cget('values'))
            horas.set('19:00')
            nivel.set('Equilibrado')
            nivel.event_generate('<<ComboboxSelected>>')
            with patch('opciones.confirmar',return_value=True) as confirmar:
                next(b for b in widgets(win) if b.winfo_class()=='TButton' and b.cget('text')=='3   Aplicar').invoke()
            self.assertIn('19:00',confirmar.call_args[0][1])
            self.assertTrue(self.a.reloj_coincide(True,19))
            nivel.set(pf.PERIMETRO)
            mapa.set('Livonia')
            mapa.event_generate('<<ComboboxSelected>>')
            root.update()
            self.assertEqual(nivel.get(),pf.DENSA)
            self.assertIn('dayzOffline.enoch',error.call_args[0][1])
            self.assertEqual(m.read(rutas)[2:],['Chernarus'])
            mapa.set('Chernarus')
            mapa.event_generate('<<ComboboxSelected>>')
            root.update()
            self.assertEqual(nivel.get(),'Equilibrado')
            self.assertEqual(horas.get(),'19:00')
            next(b for b in widgets(win) if b.winfo_class()=='TButton' and b.cget('text')=='Volver a Desarrollo').invoke()
        self.assertFalse(errores,errores)

    def test_duo_perimetro(self):
        import perfiles as pf,jugadores as j
        a=self.a
        d=pf.importar(pf.BASE/'Ejemplos/Duo-Perimetro.json')
        anterior=pf.importar(pf.BASE/'Ejemplos/Duo-NWAF.json')
        self.assertEqual(d,dict(anterior,level=pf.PERIMETRO))
        (a.m/'db').mkdir()
        m.shutil.copyfile(CE/'db/types.xml',a.m/'db/types.xml')
        folder=a.profile/'ExpansionMod/Loadouts'
        for kit in ['East','Police']: m.dump(folder/(kit+'Loadout.json'),dict(simulado=True))
        m.dump(folder/'WestLoadout.json',dict(Sets=[dict(ClassName='WEAPON',Items=[dict(ClassName=x) for x in ('Scout','Mag_Scout_5Rnd')])]))
        ids={k:str(76561197960265729+i) for i,k in enumerate(j.PLAZAS[:2])}
        a.apply(**d,cuentas=ids)
        self.assertEqual(len(m.read(a.ai)['Patrols']),34)
        self.assertTrue(a.reloj_coincide(True))
        self.assertEqual(a.settings(),d)
        self.assertFalse((a.profile/pf.inicio.MARCA).exists())
        a.apply(**dict(d,level=pf.CONTROL))
        self.assertEqual(a.cuentas(),ids)
        self.assertEqual(m.read(a.ai)['LoadBalancingCategories']['Global'][0]['MaxPatrols'],15)

    def test_amenaza_interior(self):
        import perfiles as pf, conducta, simulador, math, itertools
        import xml.etree.ElementTree as ET
        self.assertEqual(self.a.settings()['level'],pf.LATENTE)
        self.assertFalse(self.a.settings()['iman'])
        self.assertEqual(pf.validar(simulador.INICIO),pf.importar(pf.BIB/'Amenaza latente.json'))
        ejemplo=pf.importar(pf.BASE/'Ejemplos/Duo-Amenaza.json')
        self.assertEqual(ejemplo,dict(pf.importar(pf.BASE/'Ejemplos/Duo-AK.json'),level=pf.LATENTE,iman=False))
        with self.assertRaises(ValueError): pf.validar(dict(ejemplo,mapa='Livonia'))
        filas=pf.filas(pf.LATENTE)
        self.assertEqual(pf.totales(filas),(3,20,40))
        eventos={(round(float(p.get('x'))),round(float(p.get('z'))))
                 for p in ET.parse(CE/'cfgeventspawns.xml').iter('pos') if p.get('x') and p.get('z')}
        puntos=[tuple(pt) for r in filas for pt in r['puntos']]
        self.assertEqual(len(set(puntos)),40)
        self.assertTrue(set(puntos)<=eventos)
        self.assertGreater(min(math.dist(a,b) for a,b in itertools.combinations(puntos,2)),400)
        for r in filas:
            normal=conducta.modelo(r['conducta']['rol'])
            for k in ('precisionMin','precisionMax'): self.assertEqual(r[k],normal[k])
            self.assertLessEqual(r['conducta']['NoiseInvestigationDistanceLimit'],170)
            self.assertEqual(r['conducta']['DamageMultiplier'],1)
            if r['faccion'] in ('Mercenaries','Raiders'):
                self.assertEqual(r['kit'],pf.interior.KIT)
                self.assertLessEqual(r['max'],2)
        centro=pf.inicio.CATALOGO['NWAF']['centro']
        for nivel,iman,spawn in [(pf.LATENTE,(4,10),(6,13)),(pf.GUERRA[1],(13,30),(15,32))]:
            self.assertEqual(simulador.limites_locales(pf.NWAF,pf.filas(nivel)),iman)
            self.assertEqual(simulador.limites_locales(centro,pf.filas(nivel)),spawn)
            resumen=simulador.simular(dict(simulador.INICIO,level=nivel))['Resumen']
            self.assertIn('hasta %d patrullas y %d IA'%iman,resumen)
            self.assertIn('hasta %d patrullas y %d IA'%spawn,resumen)
        for grupo in pf.mapas.terreno().referencia['grupos']:
            for pt in grupo: self.assertEqual(simulador.limites_locales(pt,filas),(0,0))

    def test_equipo_y_recarga_interior(self):
        import perfiles as pf, simulador, interior, json
        a=self.a
        folder=a.profile/'ExpansionMod/Loadouts'
        m.dump(folder/'WestLoadout.json',dict(Sets=[dict(ClassName='WEAPON',Items=[dict(ClassName=x) for x in ('Scout','Mag_Scout_5Rnd')])]))
        previos={f:f.read_bytes() for f in folder.iterdir()}
        prueba=simulador.simular(simulador.INICIO)
        a.apply(**simulador.INICIO)
        self.assertFalse(a.settings()['iman'])
        self.assertNotIn('m_MongeImanes.Insert(', (a.m/'init.c').read_text('utf8'))
        for f,antes in previos.items(): self.assertEqual(f.read_bytes(),antes)
        kit=folder/(interior.KIT+'.json')
        datos=m.read(kit)
        self.assertEqual(datos,json.loads(prueba[kit.name]))
        clases=set(m.re.findall(r'"ClassName": "([a-zA-Z0-9_]+)"',json.dumps(datos)))-{'WEAPON'}
        self.assertTrue(clases<=set(e.catalog(CE)))
        self.assertTrue({'Vest','Back'}<={s['SlotName'] for s in datos['InventoryAttachments']})
        armas={'AKS74U':'Mag_AK74_30Rnd','UMP45':'Mag_UMP_25Rnd','CZ527':'Mag_CZ527_5rnd'}
        for grupo in datos['Sets']:
            self.assertEqual((grupo['ClassName'],grupo['Chance']),('WEAPON',1))
            arma=grupo['InventoryAttachments'][0]['Items'][0]
            cargador=armas.pop(arma['ClassName'])
            self.assertTrue(m.contains_class(arma,cargador))
            self.assertIn(dict(ClassName=cargador,Chance=1),grupo['InventoryCargo'])
        self.assertFalse(armas)
        filas=pf.filas(pf.LATENTE)
        self.assertEqual(m.read(a.ai),pf.patrullas(m.read(a.original),pf.LIBRE,filas))
        for patrulla in m.read(a.ai)['Patrols']:
            self.assertEqual(patrulla['Persist'],0)
            self.assertEqual(patrulla['UnlimitedReload'],4 if patrulla['Faction']=='West' else 0)
        a.apply(**dict(simulador.INICIO,iman=True))
        self.assertTrue(a.settings()['iman'])
        self.assertIn('m_MongeImanes.Insert(', (a.m/'init.c').read_text('utf8'))
        personalizado=dict(simulador.INICIO,level=pf.LIBRE,ia=filas,iman=False)
        filas[0].pop('recargaInfectados')
        pf.exportar(a.s/'ajuste.json',personalizado)
        self.assertEqual(m.read(a.s/'ajuste.json')['formato'],'MongeCo-op/1.20')
        self.assertEqual(pf.importar(a.s/'ajuste.json'),pf.validar(personalizado))
        self.assertIn('recarga contra infectados',pf.diferencias(personalizado,simulador.INICIO))
        filas[0]['recargaInfectados']=4
        with self.assertRaises(ValueError): pf.validar(personalizado)
        m.dump(kit,dict(privado=True))
        antes=a.ai.read_bytes()
        with self.assertRaises(ValueError): a.apply(**simulador.INICIO)
        self.assertEqual(a.ai.read_bytes(),antes)
        self.assertEqual(m.read(kit),dict(privado=True))

    def test_hora_arranque(self):
        import perfiles as pf, simulador
        a=self.a
        for nivel,mapa,fecha in [('Equilibrado','Chernarus','2011/09/20'),(pf.DENSA,'Livonia','2011/07/17')]:
            for h in range(24):
                d=dict(simulador.INICIO,level=nivel,mapa=mapa,horaInicio=h)
                vista=simulador.simular(d)
                self.assertIn(f'{fecha}/{h:02d}/00',vista['serverDZ.cfg'])
                self.assertIn(f'{h:02d}:00 en cada arranque',vista['Resumen'])
        for h in (0,23,9):
            a.apply('Equilibrado',True,True,horaInicio=h)
            self.assertTrue(a.reloj_coincide(True,h))
            self.assertFalse(a.reloj_coincide(True,(h+1)%24))
            self.assertEqual(a.settings().get('horaInicio',9),h)
        a.apply('Equilibrado',True,True,diurno=False,horaInicio=18)
        self.assertTrue(a.reloj_coincide(False,18))
        self.assertIn('serverTime = "SystemTime";',a.cfg.read_text('utf8'))
        pf.exportar(a.s/'tarde.json',a.settings())
        self.assertEqual(pf.importar(a.s/'tarde.json'),a.settings())
        self.assertIn('18:00',pf.diferencias(a.settings(),dict(a.settings(),diurno=True)))
        antes=a.cfg.read_bytes()
        for h in (True,False,9.0,12.5,-1,24,'08:00',None):
            with self.assertRaises(ValueError): a.apply('Equilibrado',True,True,horaInicio=h)
            with self.assertRaises(ValueError): pf.validar(dict(simulador.INICIO,horaInicio=h))
        self.assertEqual(a.cfg.read_bytes(),antes)

    def test_preparar_con_hora(self):
        a=m.Server(self.a.s,self.a.mods[0].parent,'Livonia')
        # Misión ficticia independiente para recorrer la preparación sin otra instalación.
        m.shutil.copytree(self.a.src,a.src)
        with self.assertRaises(ValueError): a.prepare(m.secrets.token_hex(12),True,True,horaInicio=24)
        self.assertFalse(a.d.exists())
        a.prepare(m.secrets.token_hex(12),True,True,horaInicio=0)
        self.assertEqual(a.settings()['horaInicio'],0)
        self.assertTrue(a.reloj_coincide(True,0))
        self.assertIn('2011/07/17/00/00',a.cfg.read_text('utf8'))
        self.assertTrue(self.a.reloj_coincide(True))

    def test_reloj_diurno(self):
        import perfiles as pf
        a=self.a
        self.assertTrue(a.reloj_coincide(True))
        p=a.m/'storage_1'/'players.db'
        p.parent.mkdir()
        p.write_bytes(b'prueba')
        a.apply('Equilibrado',True,True,diurno=False)
        self.assertTrue(a.reloj_coincide(False))
        ruta=a.s/'persistente.json'
        pf.exportar(ruta,a.settings())
        self.assertFalse(pf.importar(ruta)['diurno'])
        self.assertIn('Persistente',pf.diferencias(a.settings(),dict(a.settings(),diurno=True)))
        a.apply('Equilibrado',True,True)
        self.assertTrue(a.reloj_coincide(True))
        self.assertEqual(p.read_bytes(),b'prueba')
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True,diurno=1)
        m.write(a.cfg,a.cfg.read_text()+'serverTimePersistent = 0;')
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True)

    def test_tramos(self):
        import informes,seguimiento
        a=self.a
        d=informes.preparar(a)
        inicio=informes.datetime(2020,1,1,23,55).timestamp()
        d['inicio']=inicio
        (a.profile/'script.log').write_text(
            '23:56:00 [AI Patrol 001] Spawning 2 secreto\n'
            '00:01:00 [AI Patrol 001] Despawning 2 secreto\n'
            '00:06:00 [AI Patrol 002] bots were wiped out\n'
            '00:06:02 [AI Patrol 002] Despawning 0 secreto\n'
            '00:06:03 [AI Patrol 002] Global patrol count: 0\n')
        with patch('informes.time.time',return_value=inicio+1500):
            t=informes.resumen(a,d,0)
        for frag in ['Min 000 · 1 / 1 / 0','Min 010 · 0 / 1 / 1','Min 020 · sin eventos',
                     '24 min 00 s','Retiradas con IA · 1','Limpiezas con cero · 1']:
            self.assertIn(frag,t)
        self.assertNotIn('secreto',t)
        self.assertIn('00:06:03',seguimiento.informe(a.profile)[1])

    def test_duo_nwaf(self):
        import jugadores as j,perfiles as pf,simulador as sim,inicio
        a=self.a
        path=pf.BASE/'Ejemplos/Duo-NWAF.json'
        d=pf.importar(path)
        self.assertEqual(m.read(path)['formato'],'MongeCo-op/1.10')
        self.assertEqual(d['level'],pf.ACTIVO)
        self.assertEqual(d['jugadores']['Anfitrión']['gear'],j.CLAUX)
        self.assertEqual(d['jugadores']['Invitado 1']['gear'],j.VSD)
        self.assertEqual(d['inicio'],dict(inicio.defecto(),modo=inicio.MODOS[3],
            lugares=['NWAF','Grishino','Lopatino','Novaya','Cruce de Kabanino']))
        self.assertIn('14 patrullas y 27 IA',sim.simular(d)['Resumen'])
        (a.m/'db').mkdir()
        m.shutil.copyfile(CE/'db/types.xml',a.m/'db/types.xml')
        folder=a.profile/'ExpansionMod/Loadouts'
        m.dump(folder/'PoliceLoadout.json',dict(simulado=True))
        m.dump(folder/'WestLoadout.json',dict(Sets=[dict(ClassName='WEAPON',Items=[dict(ClassName=x) for x in ('Scout','Mag_Scout_5Rnd')])]))
        ids={k:str(76561197960265729+i) for i,k in enumerate(j.PLAZAS[:2])}
        a.apply(**d,cuentas=ids)
        code=(a.m/'init.c').read_text('utf8')
        self.assertEqual(code.count('zonas.GetRandomElement()'),1)
        for x,z in inicio.centros(d['inicio']):
            self.assertIn(f'"{x} 0 {z}"',code)
        for arma in ('MP5K','Winchester70','SVD'):
            self.assertIn(arma,code)
        self.assertFalse((a.profile/inicio.MARCA).exists())
        perfil=a.s/'exportado.json'
        pf.exportar(perfil,a.settings())
        self.assertEqual(pf.importar(perfil),d)
        for uid in ids.values(): self.assertNotIn(uid,perfil.read_text('utf8'))

    def test_claux_ak(self):
        import jugadores as j, perfiles as pf, simulador, re
        d=pf.importar(pf.BASE/'Ejemplos/Duo-AK.json')
        anterior=pf.importar(pf.BASE/'Ejemplos/Duo-CQC.json')
        self.assertEqual(anterior['jugadores']['Anfitrión']['gear'],j.CLAUX)
        anterior['jugadores']['Anfitrión']['gear']=j.CLAUX_AK
        self.assertEqual(d,anterior)
        resumen=simulador.simular(d)['Resumen']
        for texto in ('Anfitrión · Black Ops Claux · AK','KA-74 con miras abiertas','Mosin 91/30','tres cargadores de 45'):
            self.assertIn(texto,resumen)
        a=self.a
        (a.m/'db').mkdir()
        m.shutil.copyfile(CE/'db/types.xml',a.m/'db/types.xml')
        ids={k:str(76561197960265729+i) for i,k in enumerate(d['jugadores'])}
        a.apply(**dict(d,level='Equilibrado'),cuentas=ids)
        mision=(a.m/'init.c').read_text('utf8')
        numero=list(d['jugadores']).index('Anfitrión')
        codigo=mision.split(f'void MongeKit{numero}(')[1].split('Print("[MongeEquipo] Fin')[0]
        for clase in ('AK74','AK74_WoodBttstck','AK74_Hndgrd','Mosin9130','PUScopeOptic',
                      'HikingBootsLow_Black','Bandana_Blackpattern','TacticalBaconCan',
                      'AssaultBag_Black','PlateCarrierVest_Black','Rangefinder'):
            self.assertIn('"'+clase+'"',codigo)
        self.assertIn('mosin.SpawnAmmo("Ammo_762x54"',codigo)
        self.assertIn('MongeCrear(mochila, "TacticalGloves_Black")',codigo)
        self.assertEqual(codigo.count('MongeCargar(pieza, "Mag_AK74_45Rnd");'),1)
        self.assertEqual(codigo.count('MongeCrear(player, "Mag_AK74_45Rnd");'),2)
        self.assertEqual(codigo.count('"AmmoBox_762x54_20Rnd"'),2)
        for clase in ('AK_Suppressor','PSO1Optic','MP5K','Mag_MP5_30Rnd','Ammo_9x19',
                      'CombatBoots_Black','BalaclavaMask_Black','Winchester70'):
            self.assertNotIn('"'+clase+'"',codigo)
        livonia=CE.parent/'dayzOffline.enoch'
        if (livonia/'db/types.xml').is_file():
            kit=' '.join(j.lineas(d['jugadores']['Anfitrión']))
            clases=set(re.findall(r'"([A-Za-z0-9_]+)"',kit))-{'Vest','Back'}
            self.assertFalse(clases-set(e.catalog(livonia)))
        perfil=a.s/'ak.json'
        pf.exportar(perfil,a.settings())
        self.assertEqual(m.read(perfil)['formato'],'MongeCo-op/1.18')
        self.assertEqual(pf.importar(perfil),dict(d,level='Equilibrado'))
        for uid in ids.values(): self.assertNotIn(uid,perfil.read_text('utf8'))
        a.apply(**pf.importar(pf.BASE/'Ejemplos/Duo.json'),cuentas=ids)
        restaurado=(a.m/'init.c').read_text('utf8')
        self.assertIn('"Winchester70"',restaurado)
        self.assertNotIn('"AK74"',restaurado)

    def test_duo(self):
        import jugadores as j,perfiles as pf,simulador
        a=self.a
        (a.m/'db').mkdir()
        m.shutil.copyfile(CE/'db/types.xml',a.m/'db/types.xml')
        d=pf.importar(ROOT/'MongeCo-op/Ejemplos/Duo.json')
        self.assertIn(j.CLAUX,simulador.simular(d)['Resumen'])
        ids={k:str(76561197960265729+i) for i,k in enumerate(j.PLAZAS[:2])}
        a.apply(**d,cuentas=ids)
        code=(a.m/'init.c').read_text('utf8')
        for x in ('MP5K','Winchester70','Rangefinder','PistolSuppressor','GPSReceiver','HuntingOptic','SVD'):
            self.assertIn(x,code)
        self.assertEqual(code.count('"Mag_MP5_30Rnd"'),3)
        self.assertEqual(code.count('"Ammo_9x19", false, 15'),2)

    def test_copia_unica(self):
        a=self.a
        p=a.m/'storage_1'
        p.mkdir()
        (p/'players.db').write_bytes(b'test')
        a.apply('Intenso',True,True)
        copia=a.nueva_partida(a.ultima_copia)
        self.assertFalse(p.exists())
        self.assertEqual(len(list(a.copies.iterdir())),1)
        self.assertTrue((copia/'storage_1-original/players.db').exists())

    def test_diagnostico(self):
        import informes,seguimiento
        a=self.a
        (a.mods[-1]/'mod.cpp').write_text('version = "1.9.88";')
        self.assertIn('1.9.88',a.diagnostico())
        d=informes.preparar(a)
        (a.profile/'nuevo.RPT').write_text('Load existing setting file:$mission:expansion/settings/AIPatrolSettings.json\nUsed memory: 3145728 KB\nENTITY (E): fallo\n')
        t=informes.resumen(a,d,0)
        for v in ('3.00 GiB','error en el RPT · 1','AIPatrolSettings detectada'):
            self.assertIn(v,t)
        self.assertEqual(seguimiento.extraer('Sniper Patrol category patrol count: 2')[1],{'Sniper Patrol':'2'})

    def test_regreso_nwaf(self):
        import inicio,perfiles as pf,simulador
        a=self.a
        d=pf.importar(pf.BASE/'Ejemplos/Duo-Regreso-NWAF.json')
        self.assertIn('Partida sin origen · NWAF',simulador.simular(d)['Resumen'])
        estado=d['inicio']
        for mal in [dict(anterior='otro'),dict(volver=False),dict(volver=1),dict(anterior=[])]:
            with self.assertRaises(ValueError): inicio.validar(dict(estado,**mal))
        mundo=a.m/'storage_1'
        punto=a.profile/inicio.ORIGEN
        def aplicar(): a.apply('Equilibrado',False,True,inicio=estado)
        aplicar()
        self.assertFalse(punto.exists())
        mundo.mkdir()
        (mundo/'players.db').write_bytes(b'prueba')
        aplicar()
        punto0=m.read(punto)
        self.assertTrue(punto0['Pendiente'] and punto0['Anterior'])
        self.assertEqual([punto0['X'],punto0['Z']],inicio.CATALOGO['NWAF']['centro'])
        real=dict(punto0,X=3900,Z=9800,Pendiente=False)
        m.dump(punto,real)
        aplicar()
        self.assertEqual(m.read(punto),real)
        codigo=(a.m/'init.c').read_text('utf8')
        self.assertLess(codigo.index('return MongeRegreso(original)'),codigo.index('m_MongeVistos.Find(cuenta)'))
        for t in (inicio.ORIGEN,'SaveFile','LoadFile','Miembros.Insert(cuenta)','MongeLibre(candidato, true)','float paso = 0'):
            self.assertIn(t,codigo)
        with patch.object(Path,'touch',side_effect=OSError),self.assertRaises(OSError):
            a.nueva_partida()
        self.assertEqual(m.read(punto),real)
        copia=a.nueva_partida()
        self.assertFalse(punto.exists())
        self.assertTrue((a.profile/inicio.MARCA).exists())
        a.restore(copia)
        self.assertEqual(m.read(punto),real)
        self.assertEqual((mundo/'players.db').read_bytes(),b'prueba')

    def test_botin(self):
        import perfiles as pf,re
        a=self.a
        path=a.m/'init.c'
        base=path.read_bytes()
        a.apply('Equilibrado',True,True)
        self.assertFalse(a.mision_pendiente())
        for p in m.read(a.ai)['Patrols']:
            self.assertTrue(p['Name'].startswith('Monge113_') and p['CanBeLooted']==1)
        a.apply('Equilibrado',True,True)
        codigo=path.read_text('utf8')
        self.assertEqual(codigo.count('void MongePatrullas()'),1)
        for t in ('GetMagazine(0)','GetRandomMagazineTypeName','chamberableFrom','Ammo_45ACP','Math.Ceil(maximo * 0.5)','m_MongeRevisados.Find(bot)','objeto.RemoveAllAgents','lote >= 4'):
            self.assertIn(t,codigo)
        clases=set(re.findall(r'"([A-Za-z0-9_]+)"',(pf.BASE/'botin.c').read_text('utf8')))-{'Back','Monge113_'}
        self.assertGreater(len(clases),30)
        self.assertFalse(clases-set(e.catalog(CE)))
        self.assertIn('bool botin = true;',codigo)
        self.assertNotIn('@',codigo)
        a.apply('Equilibrado',True,True,botin=False,iman=False)
        codigo=path.read_text('utf8')
        self.assertIn('bool botin = false;',codigo)
        self.assertIn('RemoveDeceased(primero)',codigo)
        self.assertNotIn('m_MongeImanes.Insert(',codigo)
        ruta=a.s/'opcion.json'
        pf.exportar(ruta,a.settings())
        self.assertFalse(pf.importar(ruta)['botin'])
        self.assertFalse(pf.importar(ruta)['iman'])
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True,iman=1)
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True,botin=1)
        a.apply(**pf.importar(pf.BASE/'Configuraciones/Sin-patrullas.json'),atajos=False)
        self.assertEqual(path.read_bytes(),base)

    def test_perimetros_discretos(self):
        import perfiles as pf, mapa
        for nivel,total in [(pf.CONTROL,28),(pf.PERIMETRO,40),(pf.SWAROG,47)]:
            terreno='Livonia' if nivel==pf.SWAROG else None
            self.assertEqual(pf.totales(pf.filas(nivel))[2],total)
            obj,_,_=mapa.fuentes(mapa=terreno)
            patrullas=pf.patrullas(obj,nivel,mapa=terreno)['Patrols']
            for p in patrullas:
                self.assertLessEqual(p['NoiseInvestigationDistanceLimit'],360)
                if p['Behaviour']=='HALT': continue
                self.assertEqual(p['Behaviour'],'ROAMING_LOCAL')
                if p['Faction'] in ('West','East','Mercenaries'):
                    self.assertEqual((p['Speed'],p['DefaultStance'],p['UnderThreatSpeed']),('WALK','CROUCHED','JOG'))
                    self.assertGreaterEqual(p['MaxFlankingDistance'],260)
                    self.assertLessEqual(p['FormationLooseness'],.25)

    def test_limites_suministros(self):
        import perfiles as pf
        c=(pf.BASE/'botin.c').read_text('utf8')
        for viejo in ('foreach (eAIBase bot: eAIBase.eAI_GetAll()', 'foreach (eAIGroup grupo: eAIGroup.GetAll()', 'GetItemSize(', 'MongeOcupado', 'TaloonBag_Green', 'i < 64'):
            self.assertNotIn(viejo,c)
        for actual in ('if (!agentes)','if (!grupos)','m_MongeViajeros.Count() >= 1','m_MongePulso % 120','GetGroupByID','lote.Remove(indice)','municion < 70','!reserva && municion < 95','MongeObservar','bot.m_eAI_IsInCover','IsUnderRoof(bot)','Expansion_IsEnterable()', 'ExcludedRoamingBuildings','eAI_GetRoamingPosition(origen)'):
            self.assertIn(actual,c)
        barra=(pf.BASE/'atajos.c').read_text('utf8')
        self.assertIn('barra.Resize(8)',barra)
        self.assertIn('i < 8 && i < huecos',barra)

    def test_botin_116(self):
        import perfiles as pf,re
        c=(pf.BASE/'botin.c').read_text('utf8')
        def lista(nombre):
            bloque=re.search(r'TStringArray '+nombre+r' = \{([^}]+)',c)[1]
            return re.findall(r'"(\w+)"',bloque)
        calibres,lote=lista('calibres'),lista('lote')
        self.assertEqual(len(calibres),len(set(calibres)))
        self.assertEqual(len(set(calibres)),13)
        self.assertEqual(c.count('Ammo_45ACP'),1)
        self.assertIn('Ammo_45ACP',calibres)
        self.assertIn('calibres[calibres.GetRandomIndex()]',c)
        self.assertEqual(len(lote),len(set(lote)))
        self.assertEqual(len(lote),66)
        for x in ('BrisketSpread','DogFoodCan','DisinfectantAlcohol','DisinfectantSpray','Pear','BaseballBat','CowSteakMeat'):
            self.assertIn(x,lote)
        for destino in (CE,CE.parent/'dayzOffline.enoch'):
            if (destino/'db/types.xml').is_file():
                self.assertFalse(set(lote+calibres)-set(e.catalog(destino)))
        for x in ('ChangeFoodStage(FoodStageType.DRIED)','!carne.IsFoodDried()', 'm_MongeRecientes.Count() > 12',
                  'm_MongeRecientes.RemoveOrdered(0)','lote.Find(reciente)','intento < 4','tipo == "BaseballBat"'):
            self.assertIn(x,c)
        self.assertEqual(c.count('CreateAttachment('),1)

    def test_informe_116(self):
        import informes
        a=self.a
        d=informes.preparar(a)
        datos='[MongeBotin] Hallazgo Apple\n'*2+'[MongeBotin] Hallazgo DogFoodCan\n[MongeBotin] Extras 3 Cartuchos 15 Propia 1\n[MongeBotin] Extras 2 Cartuchos 10 Propia 0\n'
        (a.profile/'script_1.log').write_text(datos,encoding='utf8')
        t=informes.resumen(a,d,0)
        for x in ('Tipos de suministros · 2','Extras · 5','Reserva propia · 1','Cartuchos añadidos · 25','Apple, DogFoodCan'):
            self.assertIn(x,t)
        self.assertNotIn('.45 ACP',t)

    def test_horas_informes(self):
        import informes
        p=self.a.s/'2026-12-31_02-09-43-471278.txt'
        p.write_text('cabecera\n70 min 59 s · código de salida 1',encoding='utf8')
        self.assertIn('Inicio 02:09:43   ·   Fin 03:20:42',informes.etiqueta(p))
        p.write_text('cabecera\nFin no observado · informe recuperado',encoding='utf8')
        self.assertIn('Fin no observado',informes.etiqueta(p))
        p=self.a.s/'2026-12-31_23-59-00-000000.txt'
        p.write_text('cabecera\n2 min 00 s · código de salida 0',encoding='utf8')
        self.assertIn('Fin 01/01/2027 00:01:00',informes.etiqueta(p))
        d=informes.preparar(self.a)
        with patch('informes.time.time',return_value=d['inicio']+77):
            ruta=informes.carpeta(self.a)/informes.finalizar(self.a,d,0)
        fin=informes.datetime.fromtimestamp(d['inicio']+77)
        self.assertTrue(informes.etiqueta(ruta).endswith(fin.strftime('%H:%M:%S')))

    def test_informe_115(self):
        import informes
        a=self.a
        d=informes.preparar(a)
        datos="Function: 'MongeRelevo'\n"*2+"Function: 'MongeAtraer'\n[MongeBotin] Extras 3 ACP 13\n[MongeIman] Objetivo de edificio\n[MongeBotin] Extras 1 ACP 0\n[MongeTactica] Vivas 5 cubiertas 2 techo 1\n"
        (a.profile/'script_1.log').write_text(datos,encoding='utf8')
        (a.profile/'sesion.RPT').write_text(datos+'ENGINE (F): Crashed\n',encoding='utf8')
        t=informes.resumen(a,d,-1073740940)
        for valor in ('Excepciones MongeCo-op en script · 3','MongeRelevo · 2','Extras · 4','Destinos de edificio · 1','Con .45 ACP · 1 (13 cartuchos)','En cobertura · 2 · Bajo techo · 1','fallo fatal','0xC0000374'):
            self.assertIn(valor,t)

    def test_informe_botin(self):
        import informes
        a=self.a
        d=informes.preparar(a)
        datos='[MongeBotin] Casillas 6/24\n[MongeBotin] Casillas 6/25\n[MongeBotin] Sin capacidad\n[MongeBotin] Sin hueco para agua\n[MongeInicio] Regreso aceptado\n[MongeInicio] Regreso sin puesto\n[MongeRelevo] Origen liberado con bajas 2\n[MongeIman] Patrulla en ruta hacia X 1 Z 2\n'
        for f in ('script_1.log','sesion.RPT'): (a.profile/f).write_text(datos,encoding='utf8')
        t=informes.resumen(a,d,0)
        for valor in ('25 % · 1','tras bajas · 1','zonas imán · 1','Por debajo · 2','Avisos de suministros · 1','Regresos aceptados · 1','Sin puesto seguro · 1'):
            self.assertIn(valor,t)

    def test_inicio_mundo(self):
        import inicio,perfiles as pf
        a=self.a
        d=pf.importar(pf.BASE/'Ejemplos/Inicio-interior.json')
        d['level']='Equilibrado'
        base=(a.m/'init.c').read_bytes()
        marca=a.profile/inicio.MARCA
        mundo=a.m/'storage_1'
        mundo.mkdir()
        (mundo/'players.db').write_bytes(b'prueba')
        a.apply(**d)
        self.assertFalse(marca.exists())
        self.assertEqual((a.src/'cfgplayerspawnpoints.xml').read_bytes(),(a.m/'cfgplayerspawnpoints.xml').read_bytes())
        codigo=(a.m/'init.c').read_text('utf8')
        self.assertLess(codigo.index('pos = MongeInicio'),codigo.index('GetGame().CreatePlayer'))
        self.assertNotIn('SetPosition(',codigo)
        self.assertNotIn('@',codigo)
        self.assertEqual(codigo.count('GetRandomElement()'),1)
        for t in ('DeleteFile(marca)','m_MongeVistos.Find(cuenta)','>= 5','300 * 1000',
                  'SurfaceIsSea','SurfaceIsPond','SampleNavmeshPosition','IsBoxCollidingGeometry',
                  'IsDayZCreature','IsBuilding','IsPointInside','return original;'):
            self.assertIn(t,codigo)
        a.apply(**d)
        self.assertEqual((a.m/'init.c').read_text('utf8'),codigo)
        copia=a.nueva_partida(a.ultima_copia)
        self.assertTrue(marca.exists())
        self.assertFalse(mundo.exists())
        a.restore(copia)
        self.assertFalse(marca.exists())
        self.assertEqual((mundo/'players.db').read_bytes(),b'prueba')
        a.apply('A medida',True,True,ia=[],atajos=False)
        self.assertEqual((a.m/'init.c').read_bytes(),base)

    def test_inicio_fallo(self):
        import inicio
        a=self.a
        a.apply('Equilibrado',False,True,inicio=inicio.defecto())
        mundo=a.m/'storage_1'
        mundo.mkdir()
        with patch.object(Path,'touch',side_effect=OSError),self.assertRaises(OSError):
            a.nueva_partida()
        self.assertTrue(mundo.exists())
        (a.m/'init.c').write_text('cambios externos')
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True,botin=False)
        self.assertEqual((a.m/'init.c').read_text(),'cambios externos')

    def test_inicio_equipo(self):
        import inicio,jugadores as j
        a=self.a
        (a.m/'db').mkdir()
        m.shutil.copyfile(CE/'db/types.xml',a.m/'db/types.xml')
        plazas={k:dict(gear=g,custom={}) for k,g in zip(j.PLAZAS,[j.VSD,j.DMR])}
        ids={k:str(76561197960265729+i) for i,k in enumerate(plazas)}
        a.apply('Equilibrado',False,True,inicio=inicio.defecto(),jugadores=plazas,cuentas=ids)
        p=a.m/'init.c'
        codigo=p.read_text('utf8')
        for s in ('agua.SetHealth01','agua.SetLiquidType(LIQUID_WATER)','agua.SetQuantityMax()',
                  'agua.RemoveAllAgents()','agua.GetAgents()','agua.GetQuantityMax()','ObjectDelete(agua)'):
            self.assertEqual(codigo.count(s),2)
        self.assertIn('MongeInicio',codigo)
        self.assertNotIn('zonas.GetRandomElement()',codigo)
        a.apply('Equilibrado',False,True,inicio=inicio.defecto())
        self.assertNotIn('MongeCrear',p.read_text('utf8'))
        self.assertIn('MongeInicio',p.read_text('utf8'))

    def test_catalogo_ce(self):
        import inicio,xml.etree.ElementTree as ET
        centros={tuple(round(float(x)) for x in p.get('pos').split()[::2])
                 for p in ET.parse(CE/'mapgrouppos.xml').getroot()}
        eventos={(round(float(p.get('x'))),round(float(p.get('z'))))
                 for p in ET.parse(CE/'cfgeventspawns.xml').iter('pos') if p.get('x') and p.get('z')}
        import perfiles as pf
        for fila in pf.filas(pf.ACTIVO)[:3]:
            for pt in fila['puntos']: self.assertIn(tuple(pt),eventos)
        for lugar in inicio.CATALOGO.values():
            self.assertIn(tuple(lugar['centro']),centros)
            self.assertIn(tuple(lugar['origen']),eventos)

    def test_activo(self):
        import perfiles as pf,simulador as sim,mapa
        obj,edif,_=mapa.fuentes()
        rows=pf.filas(pf.ACTIVO)
        self.assertEqual(pf.totales(rows),(4,14,27))
        self.assertEqual(pf.patrullas(obj,pf.ACTIVO),pf.patrullas(obj,pf.LIBRE,rows))
        puntos=mapa.candidatos(rows,obj,edif)
        self.assertEqual(len(set(map(tuple,sum(puntos[:3],[])))),45)
        self.assertTrue(all(sim.cobertura(rows,puntos).values()))
        self.assertFalse(any(mapa.riesgo(v['centro'],150,rows,puntos)==2 for v in pf.inicio.CATALOGO.values()))
        self.assertEqual(mapa.riesgo(puntos[1][0],150,rows,puntos),2)
        self.assertIn('18/42',sim.simular(dict(sim.INICIO,level=pf.ia19.VIVO))['Resumen'])

    def test_bajas_ia(self):
        import informes
        a=self.a
        d=informes.preparar(a)
        (a.profile/'script.log').write_text('[AI Patrol 001] bots were wiped out secreto')
        t=informes.resumen(a,d,0)
        self.assertIn('eliminadas según el registro · 1',t)
        self.assertNotIn('secreto',t)

    def test_chernarus_vivo(self):
        import conducta as c,perfiles as pf,simulador as sim,mapa
        filas=pf.filas(c.VIVO)
        self.assertEqual(pf.totales(filas),(4,14,27))
        self.assertEqual([x['grupos'] for x in filas],[3,3,2,2,2,2])
        self.assertEqual([x['conducta']['ThreatDistanceLimit'] for x in filas],[200,400,400,550,400,700])
        self.assertEqual([x['conducta']['NoiseInvestigationDistanceLimit'] for x in filas],[150,300,300,400,300,300])
        muestra,edificios,_=mapa.fuentes()
        pts=mapa.candidatos(filas,muestra,edificios)
        self.assertTrue(all(pts))
        self.assertEqual(len(mapa.anillos(filas[0])),5)
        resultado=pf.patrullas(muestra,c.VIVO)
        self.assertEqual(resultado,pf.patrullas(muestra,pf.LIBRE,filas))
        for p in resultado['Patrols']:
            self.assertEqual((p['HeadshotResistance'],p['DamageMultiplier'],p['DamageReceivedMultiplier']),(0,1,1))
            self.assertEqual(p['EnableFlankingOutsideCombat'],-1 if p['Behaviour']=='HALT' and p['NumberOfAIMax']==1 else 1)
            if p['Faction']=='Guards':
                self.assertEqual((p['Behaviour'],p['Speed'],p['Loadout']),('HALT','STATIC','PoliceLoadout'))
            if p['Loadout']==pf.SNIPER_LOADOUT:
                self.assertGreater(p['MinDistRadius'],p['ThreatDistanceLimit'])
        self.assertIn('27 IA',sim.simular(dict(sim.INICIO,level=c.VIVO))['Resumen'])

    def test_roles_y_dificultad(self):
        import conducta as c,perfiles as pf,simulador as sim
        for rol in c.ROLES:
            valores=[]
            for dificultad in c.DIFICULTAD:
                r=pf.fila(pf.SNIPER_ROLE if rol=='Francotirador' else 'East')
                r.update(c.modelo(rol,dificultad))
                p=pf.patrullas(sim.plantilla(),pf.LIBRE,[r])['Patrols'][0]
                self.assertNotIn('rol',p)
                self.assertEqual(p['Faction'],'West' if rol=='Francotirador' else 'East')
                for k in c.NUM: self.assertEqual(p[k],r['conducta'][k])
                valores.append(p['AccuracyMax'])
            self.assertLess(valores[0],valores[1])
            self.assertLess(valores[1],valores[2])
        r=pf.filas(c.VIVO)[2]
        r['conducta'].update(EnableFlankingOutsideCombat='Activar',HeadshotResistance=.2,DamageMultiplier=.6)
        p=pf.patrullas(sim.plantilla(),pf.LIBRE,[r])['Patrols'][0]
        self.assertEqual((p['EnableFlankingOutsideCombat'],p['HeadshotResistance'],p['DamageMultiplier']),(1,.2,.6))

    def test_vision_reversible(self):
        import conducta as c
        a=self.a
        path=a.profile/'ExpansionMod/Settings/AISettings.json'
        path.parent.mkdir()
        original=dict(m_Version=20,Admins=['simulado'],OtraClave=True)
        original[c.NOCHE]={'0':100.,'1':10.,'3':60.}
        m.dump(path,original)
        a.apply('Equilibrado',True,True,vision={'0':75,'1':15})
        editado=m.read(path)
        self.assertEqual(editado['Admins'],original['Admins'])
        self.assertEqual(editado[c.NOCHE],{'0':75,'1':15,'3':60})
        self.assertEqual(m.read(a.ultima_copia/a.d.name/path.relative_to(a.d)),original)
        a.apply('Exploración',True,True)
        self.assertEqual(m.read(path),original)
        a.apply('Equilibrado',True,True,vision={'0':82,'1':12})
        m.dump(path,original)
        with self.assertRaises(ValueError): a.apply('Intenso',True,True)
        self.assertEqual(m.read(path),original)

    def test_vision_fallo(self):
        import conducta as c
        a=self.a
        path=a.profile/'ExpansionMod/Settings/AISettings.json'
        path.parent.mkdir()
        obj={'m_Version':21,c.NOCHE:{'0':100,'1':10}}
        m.dump(path,obj)
        v={'0':60,'1':5}
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True,vision=v)
        obj['m_Version']=20
        m.dump(path,obj)
        write=m.write
        def fallo(p,data):
            if p==a.ai: raise OSError('simulado')
            write(p,data)
        with patch('motor.write',fallo),self.assertRaises(OSError):
            a.apply('Equilibrado',True,True,vision=v)
        self.assertEqual(m.read(path),obj)
        self.assertFalse((a.d/'vision-original.json').exists())

    def test_perfil_19(self):
        import conducta as c,perfiles as pf,simulador as sim
        rows=pf.filas(c.VIVO)
        d=dict(sim.INICIO,level=pf.LIBRE,ia=rows,vision={'0':73,'1':10})
        ruta=self.a.s/'muestra.json'
        pf.exportar(ruta,d)
        self.assertEqual(m.read(ruta)['formato'],'MongeCo-op/1.9')
        self.assertEqual(pf.importar(ruta),pf.validar(d))
        self.assertIn('AISettings · solo cambios',sim.simular(d))
        rows[0]['conducta']['ThreatDistanceLimit']=240
        self.assertIn('Amenaza máxima',pf.diferencias(pf.importar(ruta),d))
        for k,x in [('NoiseInvestigationDistanceLimit',0),('Formation','Otra'),('HeadshotResistance',1),
                    ('DamageReceivedMultiplier',float('nan')),('Speed','STATIC'),('Admins',[])]:
            mala=dict(rows[0],conducta=dict(rows[0]['conducta'],**{k:x}))
            with self.assertRaises(ValueError):pf.filas(pf.LIBRE,[mala])
        for v in [{'0':10},{'0':True,'1':3},{'0':20,'1':-1}]:
            with self.assertRaises(ValueError):pf.validar(dict(d,vision=v))

    def test_tiradores_por_faccion(self):
        import conducta as c,perfiles as pf,mapa
        rows=[]
        for fac in ('West','East','Raiders'):
            r=pf.filas(c.VIVO)[-1]
            r.pop('puntos')
            r['conducta']['bando']=fac
            rows.append(r)
        obj,edif,_=mapa.fuentes()
        result=pf.patrullas(obj,pf.LIBRE,rows)
        self.assertEqual(pf.totales(rows),(3,6,6))
        self.assertEqual({x['Faction'] for x in result['Patrols']},{'West','East','Raiders'})
        self.assertTrue(all(mapa.candidatos(rows,obj,edif)))
        with self.assertRaises(ValueError):pf.filas(pf.LIBRE,rows+[rows[0]])

    @ventana
    def test_editor_conducta(self):
        import tkinter as tk
        import conducta as c,perfiles as pf,opciones,mapa
        from pruebas_modos import widgets
        root=tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        errores=[]
        root.report_callback_exception=lambda t,v,tb: errores.append(v)
        salida=[]
        opciones.editor(root,pf.filas(c.VIVO),salida.append)
        root.update()
        def pulsar(texto):
            next(w for w in widgets(root) if w.winfo_class()=='TButton' and w.cget('text')==texto).invoke()
        with patch('tkinter.messagebox.showerror') as error:
            pulsar('Comportamiento y dificultad…')
            nivel=next(w for w in widgets(root) if w.winfo_class()=='TCombobox' and 'Veterano' in w.cget('values'))
            nivel.set('Veterano')
            nivel.event_generate('<<ComboboxSelected>>')
            root.update()
            pulsar('Aceptar valores')
            pulsar('Actualizar fila')
            pulsar('Aceptar lista')
            error.assert_not_called()
        self.assertFalse(errores,errores)
        self.assertEqual(salida[0][0]['precisionMax'],18)
        ventana=mapa.Mapa(root,salida[0],lambda r:None)
        root.update()
        self.assertEqual(len(ventana.radios.winfo_children()),5)
        self.assertFalse(errores,errores)

    def test_equipo(self):
        a=self.a
        names=set(e.catalog(CE))
        print('Catálogo',len(names))
        for name,fields in e.SETS.items():
            if not fields: continue
            self.assertFalse({x for v in fields.values() for x in v.split()}-names)
            a.apply('Equilibrado',True,True,'3,5',2,name)
            self.assertIn('serverTimeAcceleration = 3.5;',a.cfg.read_text())
            self.assertEqual(m.read(a.m/'MongeEquipo.json'),e.preset(fields))
            self.assertEqual(m.read(a.m/'cfggameplay.json')['PlayerData']['spawnGearPresetFiles'],['MongeEquipo.json'])
        a.apply('Exploración',False,False,1,1,e.CUSTOM,{'Body':'TShirt_Green'})
        self.assertEqual(a.settings()['custom']['Body'],'TShirt_Green')
        a.apply('Exploración',False,False)
        self.assertIn('enableCfgGameplayFile = 0;',a.cfg.read_text())
        self.assertEqual(m.read(a.m/'cfggameplay.json'),m.read(CE/'cfggameplay.json'))

    def test_rechazos(self):
        a=self.a
        for v in (0,-1,65,'nan','inf'):
            with self.assertRaises(ValueError): a.apply('Equilibrado',True,True,v)
        m.dump(a.ai,dict(m_Version=33))
        with self.assertRaises(ValueError): a.apply('Equilibrado',True,True)
        self.assertFalse(a.copies.exists())

    def test_restaurar(self):
        a=self.a
        prev=a.backup()
        a.apply('Intenso',True,True)
        rename=Path.rename
        def fail(p,to):
            if p.name==a.d.name+'.restaurando': raise OSError('simulado')
            return rename(p,to)
        with patch.object(Path,'rename',fail),self.assertRaises(OSError): a.restore(prev)
        self.assertEqual(a.settings()['level'],'Intenso')
        self.assertIn('Global',m.read(a.ai)['LoadBalancingCategories'])
        a.restore(prev)
        self.assertFalse(a.original.exists())
        self.assertEqual(m.read(a.ai)['LoadBalancingCategories'],{})

    def test_escritura(self):
        a=self.a
        cfg=a.cfg.read_bytes()
        original=m.write
        def error(p,data):
            if p==a.ai: raise OSError('simulado')
            original(p,data)
        with patch.object(m,'write',error),self.assertRaises(OSError):
            a.apply('Equilibrado',True,True,6,2,'Militar completo')
        self.assertEqual(a.cfg.read_bytes(),cfg)
        self.assertFalse(a.original.exists())
        self.assertFalse((a.m/'MongeEquipo.json').exists())
        self.assertEqual(m.read(a.m/'cfggameplay.json'),m.read(CE/'cfggameplay.json'))

    def test_informe(self):
        import informes as inf
        a=self.a
        a.apply('Equilibrado',True,True)
        rpt=a.profile/'servidor.RPT'
        rpt.write_text('Average server FPS: 900\n')
        d=inf.preparar(a)
        inf.guardar(a,d)
        d['ram']=1048576
        with rpt.open('a') as f:
            f.write('Average server FPS: 25,5\nAverage server FPS: 40.5\n')
        (a.profile/'script.log').write_text('Global Expansion AI count: 6 alive, 2 deceased\n'
            'Global Expansion AI count: 2 alive, 4 deceased\nGlobal patrol count: 3\n'
            'Bandidos_2 category patrol count: 1\n[AI Patrol 001] Spawning secreto\n')
        p=inf.carpeta(a)/inf.finalizar(a,d,0)
        t=p.read_text('utf8')
        for k in ('33.0','1.00 GiB','IA vivas    6','Patrullas    3','Bandidos_2    1','1 y 0','21 IA'):
            self.assertIn(k,t)
        self.assertNotIn('secreto',t)
        self.assertIsNone(inf.recuperar(a))

    def test_parcial(self):
        import informes as inf
        a=self.a
        inf.guardar(a,inf.preparar(a))
        with patch('motor.stopped',side_effect=ValueError),self.assertRaises(ValueError):
            inf.recuperar(a)
        t=(inf.carpeta(a)/inf.recuperar(a)).read_text('utf8')
        for k in ('parciales','sin muestras','Sin muestras de FPS'):
            self.assertIn(k,t)

    def test_reinicio_limpio(self):
        import informes as inf
        a=self.a
        cfg=a.cfg.read_bytes()
        p=a.m/'storage_1'/'players.db'
        p.parent.mkdir()
        p.write_bytes(b'prueba')
        informe=inf.carpeta(a)/inf.finalizar(a,inf.preparar(a),0)
        copia=a.nueva_partida()
        self.assertFalse(p.parent.exists())
        self.assertEqual(cfg,a.cfg.read_bytes())
        self.assertTrue(a.ai.exists())
        self.assertEqual((copia/'storage_1-original'/'players.db').read_bytes(),b'prueba')
        a.restore(copia)
        self.assertEqual(p.read_bytes(),b'prueba')
        self.assertTrue(informe.exists())

    def test_rechazar_borrado(self):
        a=self.a
        with self.assertRaises(ValueError): a.nueva_partida()
        p=a.m/'storage_1'
        p.mkdir()
        with patch('motor.stopped',side_effect=ValueError),self.assertRaises(ValueError):
            a.nueva_partida()
        with patch.object(a,'backup',return_value=str(a.s)),self.assertRaises(ValueError):
            a.nueva_partida()
        m.write(a.cfg,'instanceId = 2;')
        with self.assertRaises(ValueError): a.nueva_partida()
        self.assertTrue(p.exists())

    @ventana
    def test_botones_sesion(self):
        import tkinter as tk
        import informes
        from unittest.mock import Mock
        ui=runpy.run_path(str(ROOT/'MongeCo-op/Panel.pyw'))
        a=self.a
        m.dump(a.profile/'ExpansionMod/Loadouts/WestLoadout.json',
               dict(Sets=[dict(ClassName='WEAPON',Items=[dict(ClassName=x) for x in ('Scout','Mag_Scout_5Rnd')])]))
        storage=a.m/'storage_1'
        storage.mkdir()
        root=tk.Tk()
        root.withdraw()
        win=tk.Toplevel(root)
        win.withdraw()
        def widgets(w):
            for x in w.winfo_children():
                yield x
                yield from widgets(x)
        proc=Mock(returncode=0)
        proc.poll.return_value=0
        try:
            with patch.dict(ui['produccion'].__globals__,detect=lambda:(str(a.s),str(a.mods[0].parent)),BASE=a.s), \
                 patch.object(m.Server,'start',return_value=proc),patch('tkinter.simpledialog.askstring',return_value=None), \
                 patch('tkinter.messagebox.showerror') as error,patch('tkinter.messagebox.showinfo'):
                ui['produccion'](win)
                botones={x.cget('text'):x for x in widgets(win) if x.winfo_class()=='TButton'}
                botones['Arrancar'].invoke()
                botones['Informes'].invoke()
                self.assertEqual(len(list(informes.carpeta(a).glob('*.txt'))),1)
                botones['Nueva partida · borrar y arrancar…'].invoke()
                self.assertTrue(storage.exists())
                with patch('opciones.confirmar',return_value=True),patch('tkinter.simpledialog.askstring',return_value='BORRAR'):
                    botones['Aplicar y arrancar'].invoke()
                    self.assertTrue(storage.exists())
                    botones['Nueva partida · borrar y arrancar…'].invoke()
                    self.assertFalse(storage.exists())
                    self.assertEqual(len(list(a.copies.iterdir())),2)
                error.assert_not_called()
                botones['Volver a Desarrollo'].invoke()
        finally: root.destroy()

    @ventana
    def test_panel(self):
        import tkinter as tk
        ui=runpy.run_path(str(ROOT/'MongeCo-op/Panel.pyw'))
        root=tk.Tk()
        root.withdraw()
        try:
            with patch.object(tk,'Tk',return_value=root),patch.object(root,'mainloop'),patch.dict(ui['main'].__globals__,detect=lambda:('',''),BASE=self.a.s):
                ui['main']()
                ui['editor'](root,CE,e.SETS['Cazador'],lambda data:None)
                root.update_idletasks()
                print('Panel',root.winfo_reqwidth(),root.winfo_reqheight())
        finally: root.destroy()

if __name__=='__main__': unittest.main(verbosity=2)
