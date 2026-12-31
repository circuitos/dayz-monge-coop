"""Perfiles portables por plaza. Las identidades solo se guardan en la instalación del servidor."""
import inicio
import mapas
import hashlib
import re
import tkinter as tk
from tkinter import ttk, messagebox
import equipo

VERSION='1.21.1'
PLAZAS=['Anfitrión','Invitado 1','Invitado 2','Invitado 3','Invitado 4']
COMUN='Usar equipo común'
DMR='Alex Lobo Solitario · DMR'
VSD='Alex Lobo Solitario · VSD'
CQC='Alex Lobo Solitario · CQC'
LOBOS={CQC:('Aug','ACOGOptic_6x','Mag_STANAG_60Rnd','Ammo_556x45'),
       DMR:('M14','ACOGOptic_6x','Mag_M14_20Rnd','Ammo_308Win'),
       VSD:('SVD','PSO11Optic','Mag_SVD_10Rnd','Ammo_762x54')}
ROPA=dict(Body='HuntingJacket_Summer',Legs='HunterPants_Brown',Feet='HikingBootsLow_Black',
          Back='AssaultBag_Green',Headgear='Mich2001Helmet',Gloves='WoolGlovesFingerless_Black',
          Mask='BalaclavaMask_Black',Hips='HipPack_Green',Vest='PlateCarrierVest_Green')
COMIDA='Honey ZagorkyChocolate ZagorkyPeanuts SodaCan_Kvass'
UTILES='WeaponCleaningKit LeatherSewingKit DuctTape HuntingKnife BandageDressing TetracyclineAntibiotics Epinephrine Epinephrine PetrolLighter ChernarusMap Compass'
CLAUX='Black Ops Claux'
CLAUX_AK='Black Ops Claux · AK'
SURVIVAL_HUNTER='Claux Survival Hunter'
BLACK_OPS=(CLAUX,CLAUX_AK)
NEGRO=dict(Body='TacticalShirt_Black',Legs='CargoPants_Black',Feet='CombatBoots_Black',
           Back='AssaultBag_Black',Headgear='BallisticHelmet_Black',Gloves='TacticalGloves_Black',
           Mask='BalaclavaMask_Black',Vest='PlateCarrierVest_Black')
NEGRO_LIGERO=dict(NEGRO,Feet='HikingBootsLow_Black',Gloves='',Mask='Bandana_Blackpattern')
ROPA_CAZADOR=dict(Body='HuntingJacket_Summer',Legs='HunterPants_Summer',Feet='WorkingBoots_Brown',
                  Back='HuntingBag',Headgear='BoonieHat_Olive',Gloves='LeatherGloves_Brown',
                  Vest='PressVest_Blue',Hips='MilitaryBelt')
OPCIONES=[COMUN,*equipo.SETS,*BLACK_OPS,SURVIVAL_HUNTER,VSD,DMR,CQC,equipo.CUSTOM]


def validar(plazas,ids=None):
    if not isinstance(plazas,dict) or set(plazas)-set(PLAZAS):
        raise ValueError('Revisa las plazas de jugadores.')
    for plaza,d in plazas.items():
        if not isinstance(d,dict) or set(d)!={'gear','custom'} or d['gear'] not in OPCIONES[1:] or not isinstance(d['custom'],dict):
            raise ValueError('Equipo individual incorrecto en '+plaza)
        if d['gear']==equipo.CUSTOM:
            if not all(isinstance(v,str) and len(v)<=3000 for v in d['custom'].values()):
                raise ValueError('Revisa el equipo en '+plaza)
            equipo.preset(d['custom'])
        elif d['custom']:
            raise ValueError('Elige Personalizado para usar clases propias.')
    if ids is not None:
        if not isinstance(ids,dict) or set(ids)-set(PLAZAS):
            raise ValueError('Revisa las identidades locales.')
        for plaza in set(ids)|set(plazas):
            v=ids.get(plaza,'')
            if not isinstance(v,str) or not re.fullmatch(r'7656[0-9]{13}',v) or not 76561197960265729<=int(v)<=76561202255233023:
                raise ValueError('Falta un SteamID64 válido en '+plaza)
        if len(set(ids.values()))!=len(ids):
            raise ValueError('Cada SteamID64 solo puede ocupar una plaza.')


def descripcion(d):
    g=d['gear']
    if g==SURVIVAL_HUNTER:
        return (f'{g} · Mosin 91/30 con mira PU y cinco cartuchos internos, más 20 sueltos. BK-43 con dos cartuchos '
                'cargados, diez perdigones y diez balas de reserva. Revólver .357 con seis cargados y doce sueltos. '
                'Dos latas de beicon, leche en polvo y cantimplora llena de agua limpia. Cinturón con funda y vaina, '
                'chaleco Press azul, ropa de caza de verano, botas de trabajo y mochila Hunter. GPS con pila, brújula, '
                'vendas, tetraciclina, purificación, vitaminas, cuchillo, hacha, mechero, anzuelo y cuerda.')
    if g==CLAUX_AK:
        return (f'{g} · KA-74 con miras abiertas y tres cargadores de 45 (uno montado y dos de reserva). '
                'Mosin 91/30 cargado con mira PU y dos cajas de 20 cartuchos de 7,62 × 54 mm. '
                'Portaplacas, ropa negra, pañuelo, calzado de senderismo ligero y guantes de reserva. '
                'Mochila de asalto, GPS, telémetro, brújula, agua, comida, beicon y medicinas.')
    if g==CLAUX:
        return (f'{g} · MP5-K con silenciador y tres cargadores de 30, Tundra con mira de caza, '
                'portaplacas y ropa negra, mochila de asalto, GPS, telémetro, brújula, agua, comida y medicinas.')
    if g==CQC:
        return ('Alex Lobo Solitario · CQC · AUR AX con ATOG 6×48, 60 montadas y dos reservas de 30. '
                'USG-45 con Combat Sights y pila, 25 montadas y dos reservas de 25. Ambos con silenciador. '
                '40 cartuchos de 5,56 y 50 de .45 sueltos. Casco táctico, mochila de asalto, GPS, pila extra, epoxi y suministros.')
    if g in LOBOS:
        arma,optica,mag,ammo=LOBOS[g]
        silenciador='normalizado o improvisado' if g==VSD else 'improvisado'
        return (f'{g} · {arma} + {optica}, silenciador {silenciador}. FX-45 con mira y silenciador. '
                'Un cargador montado y dos de reserva por arma. 40 cartuchos de fusil y 50 de .45 sueltos. '
                'Portaplacas con bolsillos y funda, casco táctico, mochila de asalto, epoxi, pila extra, GPS con pila, mapa, brújula sin pilas, cantimplora llena de agua limpia, miel, dos barritas, kvas, reparación y botiquín. '
                'El peso reduce la resistencia.')
    return g+(' · '+' '.join(d['custom'].values()) if d['custom'] else '')


def editor(parent,barra,editar,mission=None,ids=None):
    top=tk.Toplevel(parent)
    top.title('Equipo por jugador · solo al nacer')
    top.transient(parent)
    f=ttk.Frame(top,padding=15)
    f.pack()
    ttk.Label(f,text='Cada plaza sustituye al equipo común solo para ese jugador.',font=('Segoe UI',11,'bold')).grid(row=0,columnspan=4,sticky='w')
    ttk.Label(f,text='Plaza').grid(row=1,column=0,sticky='w')
    ttk.Label(f,text='Conjunto inicial').grid(row=1,column=1,sticky='w')
    if ids is not None:
        ttk.Label(f,text='SteamID64 local').grid(row=1,column=3)
    filas={}
    detalle=tk.StringVar()
    def configurar(plaza,i):
        actual=barra.jugadores.get(plaza,{})
        nombre=tk.StringVar(value=actual.get('gear',COMUN))
        cuenta=tk.StringVar(value=(ids or {}).get(plaza,''))
        campos=actual.get('custom',{}).copy()
        filas[plaza]=(nombre,campos,cuenta)
        ttk.Label(f,text=plaza).grid(row=i,column=0,sticky='w')
        combo=ttk.Combobox(f,textvariable=nombre,values=OPCIONES,width=30,state='readonly')
        combo.grid(row=i,column=1,padx=5,pady=4)
        def ver(*args):
            detalle.set(plaza+' · '+descripcion(dict(gear=nombre.get(),custom=campos if nombre.get()==equipo.CUSTOM else {}))[:380])
        combo.bind('<<ComboboxSelected>>',ver)
        combo.bind('<FocusIn>',ver)
        def aceptar(datos):
            campos.clear()
            campos.update(datos)
            nombre.set(equipo.CUSTOM)
            ver()
            top.after_idle(top.grab_set)
        def abrir():
            if nombre.get() in LOBOS or nombre.get() in BLACK_OPS or nombre.get()==SURVIVAL_HUNTER:
                ver()
                messagebox.showinfo('Conjunto especial','El conjunto usa accesorios anidados y cantidades exactas. Elige Personalizado para crear otro equipo desde cero.',parent=top)
                return
            try:
                editar(top,mission,equipo.SETS.get(nombre.get(),campos),aceptar)
            except Exception as exc:
                messagebox.showerror('Editor',str(exc),parent=top)
        ttk.Button(f,text='Editar…',command=abrir).grid(row=i,column=2)
        if ids is not None:
            ttk.Entry(f,textvariable=cuenta,width=21).grid(row=i,column=3,padx=5)
    for i,plaza in enumerate(PLAZAS,2):
        configurar(plaza,i)
    detalle.set('Los identificadores se introducen en Producción y quedan fuera de los perfiles exportados.')
    ttk.Label(f,textvariable=detalle,wraplength=510,justify='left').grid(row=7,columnspan=4,sticky='w',pady=8)
    def guardar():
        plazas={k:dict(gear=v.get(),custom=c if v.get()==equipo.CUSTOM else {}) for k,(v,c,_) in filas.items() if v.get()!=COMUN}
        locales={k:q.get().strip() for k,(_,_,q) in filas.items() if q.get().strip()}
        try:
            validar(plazas,locales if ids is not None else None)
        except ValueError as exc:
            messagebox.showerror('Equipo individual',str(exc),parent=top)
            return
        barra.jugadores=plazas
        if ids is not None:
            ids.clear()
            ids.update(locales)
        top.destroy()
        barra.estado.set('Plazas con equipo propio · %d. '%len(plazas)+('Pendiente de 3 Aplicar.' if ids is not None else 'Pulsa Simular o Exportar.'))
    ttk.Button(f,text='Cancelar',command=top.destroy).grid(row=8,column=0)
    ttk.Button(f,text='Aceptar asignaciones',command=guardar).grid(row=8,column=1)
    top.grab_set()


AYUDAS=r'''
    EntityAI MongeCrear(EntityAI padre, string tipo, bool equipado = false, int cantidad = -1)
    {
        EntityAI objeto;
        if (padre)
        {
            if (equipado)
                objeto = padre.GetInventory().CreateAttachment(tipo);
            else
                objeto = padre.GetInventory().CreateInInventory(tipo);
        }
        if (!objeto)
        {
            Print("[MongeEquipo] No se pudo colocar " + tipo);
            return null;
        }
        Magazine cargador = Magazine.Cast(objeto);
        if (cargador)
        {
            if (cantidad < 0)
                cantidad = cargador.GetAmmoMax();
            cargador.ServerSetAmmoCount(cantidad);
        }
        return objeto;
    }

    void MongeCargar(EntityAI arma, string tipo)
    {
        Weapon_Base fusil = Weapon_Base.Cast(arma);
        Magazine montado;
        if (fusil)
            montado = fusil.SpawnAttachedMagazine(tipo, 0);
        if (montado)
            montado.ServerSetAmmoCount(montado.GetAmmoMax());
        else
            Print("[MongeEquipo] No se pudo montar " + tipo);
    }
'''


def cantimplora_llena(contenedor, metodo):
    return [
        'ItemBase agua;',
        f'if ({contenedor}) agua = ItemBase.Cast({contenedor}.GetInventory().{metodo}("Canteen"));',
        'if (!agua) agua = ItemBase.Cast(MongeCrear(player, "Canteen"));',
        'if (agua)',
        '{',
        '    agua.SetHealth01("", "", 1.0);',
        '    agua.SetLiquidType(LIQUID_WATER);',
        '    agua.SetQuantityMax();',
        '    agua.RemoveAllAgents();',
        '    if (agua.GetLiquidType() != LIQUID_WATER || agua.GetQuantity() != agua.GetQuantityMax() || agua.GetAgents() != 0 || agua.GetHealth01() < 1.0)',
        '    {',
        '        Print("[MongeEquipo] Agua no verificada. Se retira la cantimplora.");',
        '        GetGame().ObjectDelete(agua);',
        '    }',
        '    else Print("[MongeEquipo] Canteen llena y sin agentes.");',
        '}']


def lineas(d):
    g=d['gear']
    if g==equipo.VANILLA:
        return []
    out=['player.RemoveAllItems();','EntityAI pieza;']
    if g in BLACK_OPS:
        campos=NEGRO_LIGERO if g==CLAUX_AK else NEGRO
    elif g==SURVIVAL_HUNTER:
        campos=ROPA_CAZADOR
    elif g in LOBOS:
        campos=ROPA
    else:
        campos=d['custom'] if g==equipo.CUSTOM else equipo.SETS[g]
    for k in equipo.SLOTS:
        if k=='Cargo' or not campos.get(k,'').strip():
            continue
        nombre,*extras=campos[k].split()
        out.append(f'pieza = MongeCrear(player, "{nombre}", true);')
        for x in extras:
            out.append(f'MongeCrear(pieza, "{x}", true);')
    if g in BLACK_OPS:
        out.extend(['EntityAI chaleco = player.FindAttachmentBySlotName("Vest");',
            'EntityAI bolsillos = MongeCrear(chaleco, "PlateCarrierPouches_Black", true);',
            'MongeCrear(chaleco, "PlateCarrierHolster_Black", true);',
            'if (!MongeCrear(bolsillos, "HuntingKnife")) MongeCrear(player, "HuntingKnife");'])
        if g==CLAUX_AK:
            out.extend(['pieza = MongeCrear(player, "AK74", true);',
                'MongeCrear(pieza, "AK74_WoodBttstck", true);',
                'MongeCrear(pieza, "AK74_Hndgrd", true);',
                'MongeCargar(pieza, "Mag_AK74_45Rnd");',
                'MongeCrear(player, "Mag_AK74_45Rnd");',
                'MongeCrear(player, "Mag_AK74_45Rnd");',
                'pieza = MongeCrear(player, "Mosin9130", true);',
                'MongeCrear(pieza, "PUScopeOptic", true);',
                'Weapon_Base mosin = Weapon_Base.Cast(pieza);',
                'if (!mosin || !mosin.SpawnAmmo("Ammo_762x54", WeaponWithAmmoFlags.CHAMBER | WeaponWithAmmoFlags.MAX_CAPACITY_MAG))',
                '    Print("[MongeEquipo] No se pudo cargar el Mosin");'])
        else:
            out.extend(['pieza = MongeCrear(player, "MP5K", true);',
                'MongeCrear(pieza, "MP5_PlasticHndgrd", true);',
                'MongeCrear(pieza, "MP5k_StockBttstck", true);',
                'MongeCrear(pieza, "PistolSuppressor", true);',
                'MongeCargar(pieza, "Mag_MP5_30Rnd");',
                'pieza = MongeCrear(player, "Winchester70", true);',
                'MongeCrear(pieza, "HuntingOptic", true);',
                'Weapon_Base tundra = Weapon_Base.Cast(pieza);',
                'if (!tundra || !tundra.SpawnAmmo("", 0))',
                '    MongeCrear(player, "Ammo_308Win", false, 5);'])
        out.extend(['EntityAI mochila = player.FindAttachmentBySlotName("Back");',
            'if (!MongeCrear(mochila, "Hatchet")) MongeCrear(player, "Hatchet");',
            'if (!MongeCrear(mochila, "Canteen")) MongeCrear(player, "Canteen");',
            'pieza = MongeCrear(mochila, "Rangefinder");',
            'if (!pieza) pieza = MongeCrear(player, "Rangefinder");',
            'MongeCrear(pieza, "Battery9V", true);',
            'pieza = MongeCrear(player, "GPSReceiver");',
            'MongeCrear(pieza, "Battery9V", true);'])
        if g==CLAUX:
            out.extend(['MongeCrear(player, "Ammo_9x19", false, 15);',
                        'MongeCrear(player, "Ammo_9x19", false, 15);',
                        'MongeCrear(player, "Ammo_308Win", false, 20);',
                        'MongeCrear(player, "Mag_MP5_30Rnd");',
                        'MongeCrear(player, "Mag_MP5_30Rnd");'])
        else:
            out.extend(['if (!MongeCrear(mochila, "TacticalGloves_Black")) MongeCrear(player, "TacticalGloves_Black");',
                        'MongeCrear(player, "AmmoBox_762x54_20Rnd");',
                        'MongeCrear(player, "AmmoBox_762x54_20Rnd");',
                        'MongeCrear(player, "TacticalBaconCan");'])
        for x in ('Compass BandageDressing BandageDressing '
                  'TetracyclineAntibiotics PurificationTablets VitaminBottle PetrolLighter TunaCan TunaCan Zagorky').split():
            out.append(f'MongeCrear(player, "{x}");')
    elif g==SURVIVAL_HUNTER:
        out.extend(['EntityAI cinturon = player.FindAttachmentBySlotName("Hips");',
            'EntityAI funda = MongeCrear(cinturon, "PlateCarrierHolster_Green", true);',
            'EntityAI vaina = MongeCrear(cinturon, "NylonKnifeSheath", true);',
            'if (!MongeCrear(vaina, "HuntingKnife", true)) MongeCrear(player, "HuntingKnife");',
            *cantimplora_llena('cinturon','CreateAttachment'),
            'MongeCrear(player, "TacticalBaconCan");',
            'MongeCrear(player, "TacticalBaconCan");',
            'pieza = MongeCrear(player, "Mosin9130", true);',
            'MongeCrear(pieza, "PUScopeOptic", true);',
            'Weapon_Base mosin = Weapon_Base.Cast(pieza);',
            'if (!mosin || !mosin.FillInnerMagazine("Ammo_762x54", 0))',
            '    Print("[MongeEquipo] No se pudo cargar el Mosin");',
            'pieza = MongeCrear(player, "Izh43Shotgun", true);',
            'Weapon_Base escopeta = Weapon_Base.Cast(pieza);',
            'if (!escopeta || !escopeta.FillChamber("Ammo_12gaPellets"))',
            '    Print("[MongeEquipo] No se pudo cargar la BK-43");',
            'pieza = MongeCrear(funda, "Magnum", true);',
            'if (!pieza) pieza = MongeCrear(player, "Magnum");',
            'Weapon_Base revolver = Weapon_Base.Cast(pieza);',
            'if (!revolver || !revolver.FillChamber("Ammo_357"))',
            '    Print("[MongeEquipo] No se pudo cargar el revólver");',
            'MongeCrear(player, "Ammo_762x54", false, 20);',
            'MongeCrear(player, "Ammo_12gaPellets", false, 10);',
            'MongeCrear(player, "Ammo_12gaSlug", false, 10);',
            'MongeCrear(player, "Ammo_357", false, 12);',
            'pieza = MongeCrear(player, "GPSReceiver");',
            'MongeCrear(pieza, "Battery9V", true);',
            'MongeCrear(player, "Compass");',
            'MongeCrear(player, "BandageDressing");',
            'MongeCrear(player, "BandageDressing");',
            'MongeCrear(player, "TetracyclineAntibiotics");',
            'MongeCrear(player, "PurificationTablets");',
            'MongeCrear(player, "VitaminBottle");',
            'MongeCrear(player, "Hatchet");',
            'MongeCrear(player, "PetrolLighter");',
            'MongeCrear(player, "Hook");',
            'MongeCrear(player, "Rope");',
            'MongeCrear(player, "PowderedMilk");'])
    elif g in LOBOS:
        arma,optica,mag,ammo=LOBOS[g]
        out.extend(['EntityAI chaleco = player.FindAttachmentBySlotName("Vest");',
            'MongeCrear(chaleco, "PlateCarrierPouches_Green", true);',
            'MongeCrear(player, "EpoxyPutty");',
            'MongeCrear(player, "Battery9V");'])
        reserva=mag
        corta='Mag_FNX45_15Rnd'
        if g==CQC:
            reserva='Mag_STANAG_30Rnd'
            corta='Mag_UMP_25Rnd'
            out.extend(['pieza = MongeCrear(player, "UMP45", true);',
                        'MongeCrear(pieza, "PistolSuppressor", true);',
                        'EntityAI punto = MongeCrear(pieza, "M68Optic", true);',
                        'MongeCrear(punto, "Battery9V", true);'])
        else:
            out.extend(['EntityAI funda = MongeCrear(chaleco, "PlateCarrierHolster_Green", true);',
                        'pieza = MongeCrear(funda, "FNX45", true);',
                        'if (!pieza) pieza = MongeCrear(player, "FNX45");',
                        'MongeCrear(pieza, "PistolSuppressor", true);',
                        'MongeCrear(pieza, "FNP45_MRDSOptic", true);'])
        out.extend([f'MongeCargar(pieza, "{corta}");',
            f'pieza = MongeCrear(player, "{arma}", true);',
            f'EntityAI mira = MongeCrear(pieza, "{optica}", true);'])
        if g==VSD:
            out.extend(['if (mira) MongeCrear(mira, "Battery9V", true);',
                        'if (!MongeCrear(pieza, "AK_Suppressor", true))',
                        '    MongeCrear(pieza, "ImprovisedSuppressor", true);'])
        elif g==CQC:
            out.append('MongeCrear(pieza, "M4_Suppressor", true);')
        else:
            out.append('MongeCrear(pieza, "ImprovisedSuppressor", true);')
        out.extend([f'MongeCargar(pieza, "{mag}");',
            'pieza = MongeCrear(player, "GPSReceiver");',
            'MongeCrear(pieza, "Battery9V", true);'])
        for x in [reserva,reserva,corta,corta,*COMIDA.split()]:
            out.append(f'MongeCrear(player, "{x}");')
        for x,n in [(ammo,20),(ammo,20),('Ammo_45ACP',25),('Ammo_45ACP',25)]:
            out.append(f'MongeCrear(player, "{x}", false, {n});')
        for x in [*UTILES.split(),'ImprovisedSuppressor']:
            out.append(f'MongeCrear(player, "{x}");')
        # Comprobar los huecos reales tras colocar todo el equipo original.
        out.append('EntityAI bolsa = player.FindAttachmentBySlotName("Back");')
        out.extend(cantimplora_llena('bolsa','CreateInInventory'))
    else:
        for x in campos.get('Cargo','').split():
            out.append(f'MongeCrear(player, "{x}");')
    return out


def clases_equipo(kit):
    # Una ranura identifica dónde buscar el objeto. Solo se omite en esa llamada,
    # de modo que el mismo nombre usado como objeto se sigue validando.
    codigo='\n'.join(lineas(kit))
    codigo=re.sub(r'\bFindAttachmentBySlotName\s*\(\s*"[A-Za-z0-9_]+"\s*\)', '', codigo)
    return set(re.findall(r'"([A-Za-z0-9_]+)"',codigo))


def generar(base,plazas,ids,comun):
    validar(plazas,ids)
    if not plazas:
        return base
    texto=base.decode('utf8')
    patron=r'override\s+void\s+StartingEquipSetup\s*\(\s*PlayerBase\s+player\s*,\s*bool\s+clothesChosen\s*\)\s*\{'
    matches=list(re.finditer(patron,texto))
    if len(matches)!=1 or 'MongeCrear' in texto:
        raise ValueError('No se reconoce la función de equipo de init.c. Se conserva la misión.')
    m=matches[0]
    funciones=[AYUDAS]
    cuerpo=['if (player && player.GetIdentity())','{','    string mongeId = player.GetIdentity().GetPlainId();']
    for i,k in enumerate([*plazas,None]):
        d=plazas[k] if k else comun
        codigo=lineas(d)
        if codigo:
            codigo.append('Print("[MongeEquipo] Fin del conjunto '+str(i+1)+'");')
            funciones.append('    void MongeKit%d(PlayerBase player)\n    {\n        '%i+'\n        '.join(codigo)+'\n    }\n')
        if k:
            cuerpo.extend([f'    if (mongeId == "{ids[k]}")','    {'])
            if codigo:
                cuerpo.extend([f'        MongeKit{i}(player);','        return;'])
            else:
                cuerpo.append('        mongeId = "";')
            cuerpo.append('    }')
        elif codigo:
            cuerpo.extend(['    if (mongeId != "")','    {',f'        MongeKit{i}(player);','        return;','    }'])
    cuerpo.append('}')
    return (texto[:m.start()]+'\n'.join(funciones)+'\n    '+m.group()+'\n        '+'\n        '.join(cuerpo)+texto[m.end():]).encode('utf8')


def cambios(a,plazas,ids,comun,botin=False,patrullas=False):
    import motor
    import perfiles
    mapa=comun.get('mapa')
    terreno=mapas.terreno(mapa)
    path=a.m/'init.c'
    control=a.d/'equipo-mision.json'
    anterior=a.settings()
    gestionado=anterior.get('jugadores') or anterior.get('inicio') or (control.exists() and any(motor.read(control).get(k) for k in ('botin','patrullas','atajos')))
    atajos=comun.get('atajos',True)
    gestionar=plazas or comun.get('inicio') or patrullas or atajos
    if not gestionar and not gestionado:
        return {}
    if gestionado and not control.exists():
        raise ValueError('Falta el respaldo de init.c. Revisa la copia antes de continuar.')
    actual=path.read_bytes()
    if control.exists() and gestionado:
        estado=motor.read(control)
        if hashlib.sha256(actual).hexdigest()!=estado['hash']:
            raise ValueError('init.c ha cambiado fuera del panel. Revisa la misión antes de aplicar.')
        base=estado['base'].encode('utf8')
    else:
        base=actual
    if gestionar and base.replace(b'\r\n',b'\n')!=(a.src/'init.c').read_bytes().replace(b'\r\n',b'\n'):
        raise ValueError('Solo se admite el init.c original de '+terreno.nombre+' para equipo, atajos, patrullas o inicio conjunto.')
    if plazas:
        catalogo=set(equipo.catalog(a.m))
        for kit in [*plazas.values(),comun]:
            faltan=clases_equipo(kit)-catalogo
            if faltan:
                raise ValueError('Clases fuera de types.xml para el equipo por jugador · '+', '.join(sorted(faltan)))
    nuevo=inicio.integrar(generar(base,plazas,ids,comun),comun.get('inicio'),mapa)
    bloques=[]
    if atajos:
        if 'OnClientNewEvent' in nuevo.decode('utf8'):
            raise ValueError('Misión no reconocida para asignar los atajos.')
        bloques.append((inicio.BASE/'atajos.c').read_text('utf8'))
    if patrullas:
        imanes=terreno.imanes(comun['level'] in perfiles.GUERRAS) if comun.get('iman',True) else []
        bloque=(inicio.BASE/'botin.c').read_text('utf8').replace('@BOTIN@',str(bool(botin)).lower())
        bloques.append(bloque.replace('@IMANES@','\n'.join(f'        m_MongeImanes.Insert(Vector({x}, 0, {z}));' for x,z in imanes)))
    if bloques:
        bloque='\n'.join(bloques)
        patron=r'class\s+CustomMission\s*:\s*MissionServer\s*\{'
        texto,n=re.subn(patron,lambda m:m.group()+'\n'+bloque,nuevo.decode('utf8'))
        if n!=1:
            raise ValueError('CustomMission no reconocida.')
        nuevo=texto.encode('utf8')
    return {path:nuevo,control:dict(version=VERSION,atajos=atajos,patrullas=bool(patrullas),botin=bool(botin),base=base.decode('utf8'),hash=hashlib.sha256(nuevo).hexdigest())}
