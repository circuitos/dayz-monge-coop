"""Terrenos admitidos. Cada uno conserva su misión, su mundo, sus copias y sus informes."""
import json
import math
from pathlib import Path

DIR=Path(__file__).resolve().parent/'Cartografia'
CHERNARUS='Chernarus'
LIVONIA='Livonia'


class Terreno:
    def __init__(self,nombre,mision,carpeta,lado,manana,imagen,lugares,catalogo,referencia,
                 foco,sector,imanes_guerra,rejilla):
        self.nombre=nombre
        self.mision=mision
        self.carpeta=carpeta
        self.lado=lado
        self.manana=manana
        self.imagen=imagen
        self.lugares=lugares
        self.catalogo=catalogo
        self.referencia=referencia
        self.foco=foco
        self.sector=sector
        self.imanes_guerra=imanes_guerra
        self.rejilla=rejilla

    def imanes(self,guerra=False):
        # Zonas militares del catálogo. Los perímetros concentran la atracción en su sector.
        if guerra:
            return list(self.imanes_guerra)
        puntos=list(self.imanes_guerra)
        for v in self.catalogo.values():
            if v['categoria'] in ('Aeródromos','Bases militares') and all(math.dist(v['centro'],p)>1000 for p in puntos):
                puntos.append(tuple(v['centro']))
        return puntos


def _leer(nombre):
    return json.loads((DIR/nombre).read_text('utf8'))


_livonia=_leer('livonia.json')
MALLA_LIVONIA=_livonia['malla']
MAPAS={
    CHERNARUS:Terreno(CHERNARUS,'chernarusplus','MongeCo-op',15360,'2011/09/20/09/00','Chernarus.png',
        [('Tisy',1700,14150),('Novaya',3400,13000),('NWAF',4550,10300),
         ('Vybor',3800,8900),('Zelenogorsk',2740,5310),('Stary Sobor',6110,7740),
         ('Severograd',7970,12630),('Novodmitrovsk',11500,14650),
         ('Krasnostav',11200,12200),('Berezino',12230,9540),('Gorka',9600,8810),
         ('Solnichniy',13300,6230),('Balota',4550,2450),('Cherno',6600,2460),
         ('Elektro',10480,2300),('Kamyshovo',12100,3550)],
        _leer('inicios.json'),_leer('referencia.json'),(4550,10300),'NWAF',[(4550,10300)],
        [(x,z) for x in range(2500,12001,500) for z in range(4500,13501,500)]),
    LIVONIA:Terreno(LIVONIA,'enoch','MongeCo-op-Livonia',12800,'2011/07/17/09/00','Livonia.png',
        [('Topolin',1670,7270),('Zalesie',920,5480),('Bielawa',1490,9690),('Lukow',3730,11730),
         ('Aeródromo · gas',4100,10330),('Gliniska',5020,9910),('Brena',6530,11260),('Sobótka',6280,10290),
         ('Kolembrody',8460,12020),('Tarnów',9390,10690),('Grabin',10750,11060),('Sitnik',11510,9610),
         ('Nidek',6330,8200),('Borek',9800,8300),('Lembork',8800,6700),('Radunin · gas',7450,6250),
         ('Huta',5210,5600),('Nadbór',6050,4140),('Swarog',5030,2130),('Polana',3240,2100),
         ('Gieraltów',11270,4470),('Dolnik',11290,670)],
        _livonia['inicios'],dict(grupos=_livonia['grupos'],edificios=_livonia['edificios']),
        (5350,3000),'Swarog y Nadbór',[(5030,2135),(5623,3831)],
        [(x,z) for x in range(1000,12001,500) for z in range(1000,12001,500)])
}


def terreno(nombre=None):
    nombre=nombre or CHERNARUS
    if not isinstance(nombre,str) or nombre not in MAPAS:
        raise ValueError('Mapa desconocido. Elige Chernarus o Livonia.')
    return MAPAS[nombre]
