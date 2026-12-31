"""Patrullas de Chernarus y equipo de los supervivientes de Amenaza latente."""
import conducta

NIVEL = 'Amenaza latente'
KIT = 'MongeInteriorLoadout'
# Arma, cargador, accesorios. Cada alternativa de Expansion incluye su propia reserva.
ARMAS = [('AKS74U', 'Mag_AK74_30Rnd', 'AKS74U_Bttstck'),
         ('UMP45', 'Mag_UMP_25Rnd'),
         ('CZ527', 'Mag_CZ527_5rnd', 'HuntingOptic')]


def equipo():
    def objeto(nombre, **opciones):
        return dict(ClassName=nombre, Chance=1.0, **opciones)

    def hueco(nombre, *clases):
        return dict(SlotName=nombre, Items=[objeto(c) for c in clases])

    conjuntos = []
    for arma, cargador, *accesorios in ARMAS:
        # El hueco sin nombre permite montar todos los accesorios compatibles.
        principal = objeto(arma, InventoryAttachments=[hueco('', cargador, *accesorios)])
        conjuntos.append(objeto('WEAPON',
            InventoryAttachments=[dict(SlotName='Shoulder', Items=[principal])],
            InventoryCargo=[objeto(cargador)]))
    return dict(InventoryAttachments=[
        hueco('Body', 'HuntingJacket_Autumn', 'HuntingJacket_Brown'),
        hueco('Legs', 'CargoPants_Green', 'CargoPants_Black'),
        hueco('Feet', 'HikingBoots_Brown'),
        hueco('Vest', 'PoliceVest', 'UKAssVest_Olive'),
        hueco('Back', 'HuntingBag', 'TortillaBag')],
        InventoryCargo=[objeto('BandageDressing'), objeto('HuntingKnife')], Sets=conjuntos)


def filas(fila, catalogo):
    # Orígenes de cfgeventspawns.xml. Cada fila tiene su propio cupo, incluso
    # cuando dos instalaciones usan la misma facción y el mismo equipo.
    def lugares(*nombres):
        return [catalogo[n]['origen'][:] for n in nombres]

    def grupo(faccion, rol, cupo, minimo, maximo, prob, puntos, punteria, amenaza, ruido, minutos, fijo=False):
        r = fila(faccion, cupo)
        tirador = rol == 'Francotirador'
        r.update(conducta.modelo(rol), puntos=puntos, min=minimo, max=maximo, prob=prob,
                 ruta='ROAMING' if tirador else 'ROAMING_LOCAL',
                 desde=800 if tirador else 400, hasta=1500, retirada=1800,
                 espera=180, reaparicion=minutos * 60)
        if rol in conducta.PERIMETROS:
            conducta.discreta(r)
        r.update(precisionMin=punteria[0], precisionMax=punteria[1])
        c = r['conducta']
        c.update(ThreatDistanceLimit=amenaza, NoiseInvestigationDistanceLimit=ruido)
        if fijo:
            c.update(puesto='Mantener posición', Speed='STATIC')
        if faccion in ('Mercenaries', 'Raiders'):
            r['kit'] = KIT
            c.update(Speed='WALK', UnderThreatSpeed='JOG', DefaultStance='CROUCHED', Formation='File')
        else:
            r['recargaInfectados'] = True
        return r

    return [
        # NWAF. Una patrulla móvil, un puesto y un tirador ocasional del mismo bando.
        grupo('West', 'Militar', 1, 3, 4, 100, [[4801,10664], [3952,11095]], (35,55), 420, 170, 20),
        grupo('West', 'Guardia', 1, 1, 2, 60, [[5047,9864]], (32,50), 350, 100, 25, True),
        grupo('Sniper Patrol', 'Francotirador', 1, 1, 1, 35, [[4832,10236]], (40,60), 600, 100, 25),
        # Tisy y cuatro puestos menores en Kamensk, Vybor, Zelenogorsk y Stary Sobor.
        grupo('West', 'Militar', 1, 3, 4, 100, lugares('Tisy'), (35,55), 420, 170, 20),
        grupo('West', 'Guardia', 1, 1, 2, 60, [[1465,13645]], (32,50), 350, 100, 25, True),
        grupo('West', 'Guardia', 4, 1, 2, 60, [[7817,14780], [4531,8306], [2424,5143], [6338,7800]],
              (32,50), 260, 90, 25, True),
        # Las parejas comparten facción. Los bandidos solitarios sí pueden enfrentarse a ellas.
        grupo('Mercenaries', 'Superviviente', 2, 1, 2, 85,
              [[3323,10626], [5848,10116], [5745,9286], [3275,9367], [5690,11852]],
              (26,44), 230, 100, 15),
        grupo('Mercenaries', 'Superviviente', 6, 1, 2, 85,
              lugares('Novaya', 'Devils Castle', 'Krona', 'Gorka', 'Sosnovka', 'Kozlovka',
                      'Severograd', 'Mogilevka', 'Staroye', 'Lopatino',
                      'Cruce de Kabanino', 'Zub') +
              [[6900,9868], [5248,6510], [8425,11491], [9893,6003], [9788,12660], [8775,9101]],
              (26,44), 230, 100, 15),
        grupo('Raiders', 'Bandido solitario', 3, 1, 1, 45,
              lugares('Novy Sobor', 'Krasnoye', 'Polana') +
              [[4018,7302], [2903,11594], [3695,5993], [7518,13480]], (30,48), 240, 110, 20),
    ]
