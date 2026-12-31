# MongeCo-op 1.21.1 · Cinturón y provisiones de Claux Survival Hunter

La versión 1.21 rechazaba el kit al aplicar con «Clases fuera de types.xml para el equipo por jugador · Hips». El validador trataba el nombre de la ranura como una clase. La corrección excluye solo los argumentos de FindAttachmentBySlotName. Sigue comprobando MilitaryBelt, sus accesorios, armas, munición y objetos personalizados. No hace falta editar types.xml. Se conserva el formato de perfiles 1.21.

El kit pide dos TacticalBaconCan en lugar de atún y judías y mantiene la leche en polvo. Intenta colocar una cantimplora en el cinturón y, si falla, en el inventario. Reutiliza el llenado y la comprobación de agua limpia de Lobo Solitario.

Se reprodujo el error anterior en Chernarus y Livonia. Con la corrección, la generación de misión en memoria con Hunter y VSD pasa la validación en ambos catálogos. Se verificaron las dos latas y las instrucciones de llenado. Una clase inexistente sigue siendo rechazada, incluso si se llama Hips. Quedan pendientes el inventario en una vida nueva y la comprobación de los huecos en DayZ.

# MongeCo-op 1.21 · Kit, puntería y neutralidad de Raiders

## Cambios sobre 1.20

- Añadido **Claux Survival Hunter** como conjunto por jugador para personajes nuevos: Mosin 91/30 con mira PU y depósito interno lleno; BK-43 cargada; revólver .357 cargado; munición suelta de Mosin, perdigones, slugs y .357; Press Vest azul, ropa de caza de verano, botas marrones, mochila Hunter, cinturón con funda, vaina y cantimplora; GPS con pila, brújula, vendas, medicación, vitaminas, herramientas, anzuelo, cuerda y alimentos. Las cuentas SteamID siguen fuera de los JSON exportados.
- Puntería base por rol: civiles 30–40; supervivientes y bandidos 40–60; mercenarios, militares, guardias y escoltas 50–70; francotiradores 50–75. También se revisaron las filas explícitas del perfil Amenaza latente para que no mantuvieran los rangos bajos de 1.20. Son rangos de la configuración de Expansion, no porcentajes de acierto.
- Raiders de Expansion no tenía la conducta solicitada. Se añadió un complemento de servidor que intercepta la evaluación de enemigo entre eAI y trata como neutrales las relaciones donde participa Raiders. Las llamadas jugador–IA continúan delegándose a Expansion, por lo que Raiders mantiene hostilidad contra jugadores. Se filtran además los ruidos cuyo origen sea una IA para que no reabran el combate entre facciones. El complemento va en `-serverMod`, separado de los cuatro mods públicos; no altera archivos de Expansion y no debe instalarse en los clientes.
- El panel empaqueta el PBO desde los dos fuentes versionados al arrancar y conserva una copia fechada si cambia el PBO. La carga se configura solamente al arrancar desde el panel.

## Verificación y límites

- `pruebas_modos.py`: 10 pruebas, 6 correctas y 4 omitidas por requerir interfaz. Incluye las clases del kit, rangos por rol y estructura/checksum del PBO.
- `pruebas.py` con la misión oficial dayzOffline.chernarusplus: 69 pruebas, 60 correctas y 9 omitidas por requerir interfaz.
- En una instalación temporal de DayZ Server 1.30 con CF, Dabs, Expansion Core y Expansion AI se cargó el PBO server-only y se registró la carga de los módulos de script World, Game y 4_World sin errores `SCRIPT (E)`. Esta comprobación acredita carga y compilación del script, no que la conducta de combate funcione como se pretende.
- Falta una prueba de encuentro real entre Raiders y humanos, y Raiders y cada facción IA. Hasta hacerla, la neutralidad en combate queda pendiente. Tampoco se validó todavía la creación del inventario del kit dentro de una partida.
- El kit y la puntería se aplican a vidas nuevas. No reemplazan el equipo ni la posición de personajes persistentes. Para validar el inventario hay que observar una vida nueva en un entorno de prueba sin forzar muertes.

## Fuente de compatibilidad

La firma de `eAIBase.PlayerIsEnemy` y la ruta de ruido se contrastaron con el código público de [DayZ Expansion AI, revisión 1.9.88](https://github.com/salutesh/DayZ-Expansion-Scripts/tree/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Entities/AI). La documentación de [estructura de mods DayZ](https://community.bistudio.com/wiki/DayZ%3AModding_Structure) describe `CfgMods`, PBO y el parámetro de carga. La carga y compilación de scripts se probó en un servidor temporal; el combate real sigue pendiente.

# MongeCo-op 1.20 · Amenaza latente y hora de arranque

## Distribuir las patrullas

El objetivo es encontrar adversarios armados tras un rato en el NWAF sin convertir cada disparo en una convocatoria general. En Chernarus, los perfiles nuevos parten de [Amenaza latente](interior.py). Conservamos los perfiles anteriores, los ajustes guardados y el inicio de Livonia. La guía recoge la puntería por rol. El daño sigue en ×1.

- **West** tiene un máximo de 21 efectivos. El NWAF y Tisy disponen cada uno de una escuadra de 3–4 con formación en V y un puesto opcional. En el NWAF puede aparecer un tirador del mismo bando. Kamensk, Vybor, Zelenogorsk y Stary Sobor tienen puestos de 1–2 con un 60 % de probabilidad por origen.
- **Mercenaries** agrupa a los supervivientes para evitar enfrentamientos de rutina entre ellos. Hasta ocho grupos de 1–2 buscan mejoras con `ALL`. **Raiders** aporta hasta tres bandidos solitarios con un 45 % por origen. Así puede seguir habiendo tiroteos entre facciones. Las relaciones y la decisión de abrir fuego siguen en manos de Expansion.
- El nuevo equipo intermedio reúne arma, cargador, reserva compatible, ropa, mochila, chaleco, vendas y cuchillo. El panel genera `MongeInteriorLoadout.json` solo cuando lo necesita y se detiene si encuentra una variante local diferente. Las tres alternativas usan el mismo nombre de conjunto [para que Expansion elija una](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/Core/Scripts/4_World/DayZExpansion_Core/Classes/Prefab/ExpansionPrefabObject.c#L336-L360). Comprobar montaje, munición y espacio en el juego.
- Desactivamos las zonas imán por defecto en este perfil. El radio de investigación del ruido es de 90–170 m. Los tiempos de reaparición por origen pasan a 15–25 minutos. Otro origen disponible puede activarse antes.
- West pide `UnlimitedReload=4` para infectados. Expansion [combina las opciones globales con las de patrulla y consulta el último tipo de objetivo](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Entities/AI/eAIBase.c#L1710-L1749). Esta medida busca conservar munición frente a infectados. Sigue haciendo falta poder recargar. Si hay una opción global más amplia, prevalece también. Puede desactivarse por fila.

### Comprobación de distancias

Para un jugador inmóvil, contamos orígenes dentro del intervalo de activación de cada fila, aplicamos su límite de grupos y multiplicamos por su tamaño máximo. Las coordenadas X/Z se expresan en metros.

| Ubicación | Perímetro de Guerra | Amenaza latente |
| --- | ---: | ---: |
| Centro del imán NWAF (4550, 10300) | 13 patrullas, 30 IA | 4 patrullas, 10 IA |
| Centro de aparición NWAF (3858, 9899) | 15 patrullas, 32 IA | 6 patrullas, 13 IA |

Ambos perfiles permiten 20 patrullas y 40 IA en el mapa. Los 40 orígenes nuevos están separados más de 400 m y coinciden, redondeados al metro, con puntos de [cfgeventspawns.xml](https://github.com/BohemiaInteractive/DayZ-Central-Economy/blob/7d5a0298ed1382d36e1d95c86f4b88b981961a5f/dayzOffline.chernarusplus/cfgeventspawns.xml). Ninguno se activa desde los 49 puntos de aparición costera de referencia. Los cálculos excluyen azar, patrullas ya presentes, movimientos y otros jugadores. El terreno y la navegación requieren comprobación en partida.

## Qué hace Expansion al saquear y recorrer casas

Revisión de los [scripts públicos de Expansion](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a) en la revisión `bd99afc`. La compilación de Workshop del anfitrión podría diferir.

| Situación | Comportamiento que aparece en el código |
| --- | --- |
| Infectado muerto | La IA puede [añadir el contenido del cadáver a los objetos candidatos](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Entities/AI/eAIBase.c#L3475-L3497) al detectarlo como [inactivo](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/Targets/eAIEntityTargetInformation.c#L61-L67). |
| Otra IA muerta | [Considera armas, vendas, cargadores, material de reparación y ropa equipada](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Entities/AI/eAIBase.c#L3177-L3202). También entra una IA enemiga inconsciente. |
| Humano muerto | En la [rama de jugadores](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Entities/AI/eAIBase.c#L3203-L3216) examina los huecos de hombro y arma cuerpo a cuerpo si el grupo es persistente y tiene nombre de base. Nuestras patrullas llevan [Persist](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/Patrols/eAIDynamicPatrol.c#L632-L635) a cero. Los objetos que caen al suelo se pueden evaluar por separado. |
| Casa | Puede [abrir y cerrar puertas](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Entities/AI/eAIBase.c#L11748-L11774). El grupo [elige un edificio próximo y lo marca visitado al seleccionarlo](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/eAIGroup.c#L352-L404), incluso antes de entrar. |
| Planta superior | Para un edificio accesible, el [destino habitual](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Entities/Buildings/BuildingBase.c#L236-L253) es un punto del edificio. Al [comprobar la llegada](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/FSM/states/eaistate_traversingwaypoints.c#L87-L114) se igualan las alturas para medir la distancia horizontal. No encontramos una rutina de inspección de cada habitación o planta. Puede subir si hay otro objetivo y una ruta válida. |

`ALL` amplía lo que se puede recoger. La [transición para guardar un objeto](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/FSM/states/eaistate_takeitemtoinventory.c#L43-L102) exige, entre otras condiciones, estar a dos metros como máximo y tener acceso al objeto. Las armas tienen su propio flujo. Un objeto candidato puede quedarse en su sitio.

### Mejorar la IA sin mantener una copia de Expansion

Un primer complemento propio podría utilizar [eAICallbacks](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/eaicallbacks.c) para registrar cambios de objetivo, línea de visión, amenaza y cobertura. Los avisos disponibles no confirman recogidas. Para medirlas habría que registrar transferencias reales de inventario y su procedencia. En MongeCo-op, MongeIman registra destinos y MongeTactica toma muestras cada 30 segundos. Un porche puede contar como techo.

El ensayo siguiente sería acotar dos modelos de casa y registrar la entrada y la altura en puntos interiores verificados. Probar con un grupo ocioso, una planta por vez, con abandono por amenaza o ruta fallida. Comparar visitas completadas, objetos recogidos, atascos y coste por sesión con y sin ese recorrido. Antes de distribuir el complemento hay que comprobar dependencias, firmas y si requiere instalación en los clientes.

La [licencia de Expansion](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/Scripts/Data/Licence.html) restringe la modificación y la redistribución. También hay [archivos con cláusula sin obras derivadas](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/3_Game/DayZExpansion_AI/Settings/Patrols/ExpansionAIPatrolBase.c#L1-L11). Antes de mantener una versión modificada habría que aclarar permisos con sus autores. Esta entrega utiliza configuración propia y no incluye código de Expansion ni ese complemento experimental.

## Reloj y validación

El selector comparte la misma lógica en Desarrollo y Producción. `diurno` conserva la compatibilidad con los perfiles antiguos. `horaInicio` acepta enteros de 0 a 23, con 9 por omisión. Se conserva la fecha de cada mapa. Desmarcar la casilla pide `SystemTime` con persistencia. El servidor usa la configuración guardada hasta aplicar los cambios.

Pasaron 77 pruebas con Python 3.12 y las misiones oficiales de Chernarus y Livonia, incluidas 13 de interfaz con Tk en una pantalla virtual de Linux. Se probaron las 24 horas en ambos mapas, la validación, la importación, la comparación, la simulación, la preparación y la aplicación en una instalación temporal, así como la lectura de los ajustes. Quedan pendientes en DayZ la compilación de Enforce, los inventarios al aparecer, la navegación, la frecuencia de combate y el rendimiento. El protocolo de prueba está en [PRIMERO-LUNA.txt](PRIMERO-LUNA.txt).

# MongeCo-op 1.18 · Black Ops Claux · AK y Mosin

El kit Black Ops Claux · AK lleva un KA-74 con miras abiertas y tres cargadores de 45, un Mosin 91/30 cargado con mira PU, dos cajas de 20 cartuchos de 7,62 × 54 mm y una lata de beicon. Conserva la camisa, el portaplacas y los suministros. Lleva pañuelo negro, calzado de senderismo bajo negro y guantes en la mochila. Black Ops Claux conserva la Tundra y el MP5-K.

Los perfiles con este kit se exportan como MongeCo-op/1.18. El panel sigue aceptando los perfiles 1.17. El equipo se entrega al nacer en una vida nueva. Las pruebas verifican las clases y la misión generada. La compilación de Enforce y el inventario real se comprueban al jugar.

# MongeCo-op 1.17 · Black Ops Claux · AK

La variante conserva el MP5-K, la ropa negra y los suministros de Black Ops Claux. Sustituye la Tundra, la mira de caza y los cartuchos .308 por AK74 con AK74_WoodBttstck, AK74_Hndgrd, AK_Suppressor y PSO1Optic con Battery9V. MongeCargar monta un Mag_AK74_45Rnd y MongeCrear añade otros dos al inventario. Ambas funciones solicitan la capacidad máxima de cada cargador.

Los perfiles con AK se exportan como MongeCo-op/1.17. El ejemplo Duo-AK mantiene los ajustes de Duo-CQC y cambia solo el equipo del anfitrión. Los perfiles anteriores conservan sus equipos y formatos de exportación.

Las pruebas contrastan las clases con los catálogos de Chernarus y Livonia, el código generado para la plaza, la exportación sin cuentas y el regreso al conjunto original. Quedan pendientes en DayZ la compilación de Enforce, los accesorios montados, la carga, los huecos y los atajos. Sigue P de PRIMERO-LUNA.txt.

# MongeCo-op 1.16 · Variedad y munición

Se retira el sorteo específico de .45 ACP. Una tirada de 0 a 99 decide entre intentar una reserva del arma (0–69), elegir uno de 13 tipos de munición suelta con pesos iguales (70–94) o no añadir munición (95–99). Si la primera opción falla, se intenta la segunda una sola vez. Las reservas se llenan entre el 50 y el 100 % de su capacidad. El límite es una reserva por IA.

Cada IA con espacio de carga intenta añadir un suministro y en un 10 % de las ocasiones un segundo. Se excluyen del catálogo los últimos doce suministros colocados en esta ejecución y cada extracción se retira de la lista local. Hay cuatro intentos como máximo. No se añaden mochilas. El bate puede ocupar un anclaje libre si no cabe en la carga. Para la carne se usa FoodStageType.DRIED como en Cooking.SmokeItem de DayZ. Si el estado no se confirma se retira la pieza recién creada. No se altera el equipo humano.

Los informes nuevos muestran cartuchos añadidos y clases de suministros. Se conserva la lectura del formato ACP anterior. La lista muestra la hora de fin observada por el panel. En informes anteriores se calcula sumando la duración al inicio. Una sesión recuperada sin duración no recibe una hora inventada. No se modifican archivos históricos.

Comprobaciones sin interfaz de catálogo, generación de misión, informes antiguos y nuevos y sesiones que cruzan medianoche. Falta validar en DayZ la compilación, la cantidad y variedad recuperadas, el estado de la carne y la colocación del bate. Sigue O de PRIMERO-LUNA.txt.

# MongeCo-op 1.15 · Patrullas y suministros

La sesión anterior registraba excepciones en los cuatro bucles que recorrían directamente las listas devueltas por eAIBase.eAI_GetAll y eAIGroup.GetAll. La misión guarda cada lista en una variable, comprueba su existencia y recorre índices. Para elegir una patrulla guarda identificadores y vuelve a resolver el grupo. La hipótesis se debe verificar en DayZ. No se conoce la causa del fallo de memoria al cerrar el proceso.

El contador de casillas podía devolver cero incluso al crear objetos y mantener un bucle de hasta 64 intentos por IA. Se elimina el relleno, incluida la mochila adicional. Se conserva el equipo base de Expansion. Se elige una categoría entre cinco y se intenta añadir uno o dos artículos distintos. Una tirada independiente ofrece .45 ACP suelto (25 %), una reserva de arma propia (50 %) o ninguna (25 %). El registro cuenta extras creados antes del consumo y cartuchos .45 del suplemento específico. Un inventario lleno puede impedir la entrega.

En los perímetros se conservan puntos, cupos, daño, precisión y tiempos de relevo. Se reducen las distancias para investigar ruido y la velocidad al reaccionar. Militares y mercenarios caminan agachados, con menos dispersión y límites de flanqueo de 300 y 260 m. Las bandas usan V invertida. Las zonas imán admiten una patrulla en ruta. Se revisan cada 30 s y solo se propone una salida cada 120 s. Se evita interrumpir combates y se dejan fuera solitarios y líderes bajo techo. Se busca un edificio accesible a 85 m del destino según Expansion, con alternativa en el exterior. Una orden caduca a los diez minutos si el grupo está fuera de combate. No hay coordinación nueva entre facciones. La ruta final, el uso de cobertura y el flanqueo dependen del motor.

Referencias de implementación en Expansion 1.9.88, eAIGroup.FindClosestRoamingLocationPosition, BuildingBase.eAI_GetRoamingPosition y eAIBase.m_eAI_IsInCover. El chequeo de techo usa MiscGameplayFunctions.IsUnderRoof de DayZ. El informe agrega estados cada 30 s. Un porche también puede dar positivo. Repetir las mediciones en una partida según N de PRIMERO-LUNA.txt. Las pruebas sin interfaz no compilan Enforce ni reproducen el cierre del servidor.

# MongeCo-op 1.14 · Lobo Solitario y accesos rápidos

Los perfiles Lobo Solitario existentes apuntan al mismo nombre y reciben los cambios al volver a aplicar y nacer. CQC usa Aug, ACOGOptic_6x, M4_Suppressor y cargadores STANAG de 60 y 30. UMP45 usa PistolSuppressor, M68Optic con Battery9V y Mag_UMP_25Rnd. Se mantienen los suministros, se retiran la FX-45 y la funda en CQC y se equipa cada arma en un hombro. La pila suelta es adicional a las montadas.

Se ha revisado MissionServer.OnClientNewEvent de DayZ Script Diff 806f108. El método base equipa tanto los presets nativos como los conjuntos de StartingEquipSetup. Después se enumera el inventario y se solicitan atajos desde el índice cero, limitados por GetQuickBarSize. El evento de reconexión queda intacto. Se priorizan cuchillos y barritas. Los objetos personalizados de otras clases pueden no reconocerse. Desactivar Atajos 1–7 permite recuperar la gestión original.

Pruebas sin interfaz con catálogos de Chernarus y Livonia de Central Economy 7d5a029, generación de misión, plazas ficticias y reversión. No se verifican en el motor las combinaciones de accesorios, el espacio físico, la recámara o la sincronización de la barra. Sigue M de PRIMERO-LUNA.txt. La auditoría anterior se conserva como historial.

# MongeCo-op 1.13 · Presión constante y Livonia

## Por qué se vaciaba el aeródromo

Lectura del código de Expansion AI 1.9.88 (revisión bd99afc), sin observación directa en la partida. eAIDynamicPatrol da por eliminado un grupo cuando no le quedan vivos, pero solo lo retira si su lista de bajas está vacía o si no hay jugadores dentro del radio de retirada, 1800 m en el perímetro. Los cadáveres permanecen en esa lista mientras existan, hasta 3600 s con el ajuste habitual CleanupLifetimeDeadPlayer. Quedarse en el NWAF después de limpiar bloqueaba cada origen usado, con independencia de la reaparición configurada. Reducir solo los tiempos no lo habría corregido.

El script de misión registra las bajas de las patrullas Monge113_ y las suelta de su grupo cada cinco segundos cuando no queda nadie vivo. Los cuerpos no se borran en ese paso. Se eliminan después de 20 min, o antes si hay más de 40, y nunca con un jugador a menos de 100 m. Expansion pone entonces en marcha sus propios contadores.

## Valores por defecto

| Perfil | Reaparición y espera | Tiradores, reaparición |
|---|---:|---:|
| Perímetros de Guerra y de Swarog | 30 s | 120 s |
| Resto | 45 s | 180 s |

Son mínimos. Un origen necesita además cupo libre y un jugador dentro del anillo de activación. Con un jugador más cerca que la distancia mínima, 400 m en el perímetro, no aparece nadie. Esa distancia se mantiene para evitar apariciones a la vista.

El perímetro pasa de 28 a 34 orígenes. Los seis añadidos quedan próximos al centro de la pista y mantienen separación mínima de 300 m. En la cuadrícula de 100 m siguen cubiertos los 1961 puntos. Desde los centros de NWAF, Grishino, Lopatino, Novaya y Cruce de Kabanino hay 16, 10, 7, 6 y 15 orígenes en rango. Los topes de 28 y 40 IA no cambian.

## Escasez y zonas de combate

La IA de Expansion revisada no tiene hambre, inventario objetivo ni planificación por el mapa. Gasta la munición que lleva, porque UnlimitedReload es 0, y puede recoger armas. No se desplaza a un lugar porque le falte algo. Se imita el efecto con cuatro mecanismos. Hay facciones hostiles próximas entre sí. El límite de investigación de ruido sube a 800 m en los perímetros y a 600 m en Chernarus Activo y Livonia Densa, salvo en civiles, guardias y tiradores. El relevo es rápido. Las zonas imán envían como máximo tres patrullas errantes a la zona militar más próxima, entre 450 y 2500 m, y las dejan rondando allí. También se desvían las de recorrido local, que forman los perímetros, porque Expansion guarda ROAMING_LOCAL como ROAMING. No se desvían las civiles, las que están en combate ni las que esperan en un puesto. CanBeTriggeredByAI sigue en 0 para evitar activaciones en cadena lejos de los jugadores.

## Letalidad

EnableFlankingOutsideCombat queda en 1 para todas las patrullas móviles. Los tiradores heredan el valor porque esperan en puestos HALT. En el perfil de referencia de Expansion estaba desactivado. No se han tocado la puntería, el daño, la recarga ilimitada ni la visión nocturna. Son ajustes de dificultad o contradicen la escasez.

## Botín

El objetivo baja del 50–65 % al 25–32 % de las casillas. Se añade agua o comida, en lugar de ambas, y la mochila solo cuando faltan casillas. La reserva por arma, un cargador o montón compatible al 50–100 %, no se reduce. Es la interpretación de la petición de los jugadores y puede superar por sí sola el objetivo en IA con poco espacio.

## Livonia

mapas.py reúne la misión, los límites, el reloj, los catálogos y las zonas de cada mapa. Livonia usa MongeCo-op.enoch y MongeCo-op-Livonia, con copias e informes propios. Cada perfil JSON indica su mapa y no se puede aplicar en el otro. Los orígenes proceden de cfgeventspawns.xml y los inicios de edificios de mapgrouppos.xml en 7d5a029. Se excluyen con margen las ocho áreas de cfgEffectArea.json, que cubren el aeródromo de Lukow y la zona de Radunin. El centro del perímetro es X 5350, Z 3000. El nombre Swarog para el conjunto militar de X 5030, Z 2135 y el resto de etiquetas son orientativos. La malla de Livonia Densa cubre 514 de 529 puntos interiores en la estimación geométrica.

46 IA en 12,8 km de lado frente a 27 en los 15,4 km de Chernarus Activo suponen unas 2,5 veces más IA por superficie de mapa, contando el mar de Chernarus como superficie. Sobre tierra firme la diferencia es menor. El coste en FPS no se ha medido.

## Verificación

55 pruebas de regresión y 7 de aislamiento con Python 3.12, incluidas 12 gráficas. Cubren la conservación de Chernarus al preparar, aplicar, archivar y restaurar Livonia, la geometría contra los datos oficiales, las áreas con gas, el cambio de mapa en ambos paneles, el script generado, los tiempos, el flanqueo, el botín y la brújula. Las pruebas leen el texto del script y no lo compilan.

Pendiente en el anfitrión la compilación Enforce, el tiempo real entre bajas y aparición, los desplazamientos hacia zonas imán, el saqueo de cadáveres soltados, el inventario, el terreno de Livonia y la carga. Sigue L de PRIMERO-LUNA.txt. Los apartados siguientes son históricos.

# MongeCo-op 1.12 · Regreso y botín

La 1.11 consumía la marca al primer nacimiento, descartaba cuentas repetidas y perdía el centro al reiniciar. El equipo se aplicaba por otra vía. Ahora el primer puesto aceptado y los identificadores internos del grupo se guardan en Perfil/MongeOrigen112.json. El regreso se resuelve antes de consultar la ventana y antes de CreatePlayer. La recuperación opcional para partidas antiguas fija un puesto cerca del lugar elegido para todos los nuevos personajes. No recupera la coordenada histórica. Nueva partida archiva el origen anterior. Los fallos de lectura, escritura y terreno se anuncian en script.

El panel identifica sus grupos de Expansion con Monge112_ y habilita su saqueo. Cada segundo se procesan hasta cuatro IA vivas nuevas. Se conserva el equipo, se intenta añadir mochila si faltan huecos y no hay una puesta, y se priorizan reservas compatibles, agua limpia y alimento. Se mide la superficie de los objetos en las cuadrículas de los accesorios equipados utilizables. Se intenta completar hasta un objetivo aleatorio del 50 al 65 % con hasta 64 intentos, sin retirar objetos ni reponer lo consumido. El último objeto puede superar el objetivo. Si no cabe, puede quedar por debajo. El informe usa solo los mensajes de script para evitar duplicados del RPT.

Referencias locales de revisión de interfaces de DayZ 806f108 y Expansion bd99afc. Pruebas aisladas de generación, catálogos, archivo de origen, restauración y mensajes simulados. Las pruebas gráficas requieren --interfaz. Pendientes en el anfitrión la compilación Enforce, el comportamiento de las patrullas, el terreno, el inventario real y la carga. Sigue K de PRIMERO-LUNA.txt. Los apartados siguientes son históricos.

# MongeCo-op 1.11 · Perímetro de Guerra

## Diseño

El límite global de una sesión puede quedar libre si ningún origen cumple simultáneamente las condiciones de distancia, espera y categoría. Para ensayar la distribución se ofrecen dos variantes con las mismas posiciones, tamaños, equipos y comportamiento. Cambian solo los cupos. La variante de 28 sirve para controlar la carga, sin reproducir el perfil anterior de ningún anfitrión.

| Fila | Grupos en 28 | Grupos en 40 | IA por grupo |
|---|---:|---:|---:|
| Civiles | 3 | 4 | 1–2 |
| Solitarios | 4 | 4 | 1 |
| Bandas | 2 | 3 | 2–3 |
| West | 1 | 2 | 2–3 |
| East | 1 | 1 | 2–3 |
| Mercenarios | 1 | 2 | 2 |
| Guardias | 1 | 2 | 2 |
| Tiradores West | 2 | 2 | 1 |

Los 28 orígenes se seleccionaron de [cfgeventspawns.xml](https://github.com/BohemiaInteractive/DayZ-Central-Economy/blob/7d5a029/dayzOffline.chernarusplus/cfgeventspawns.xml) y se contrastaron con 814d1ab. Centro de referencia X 4550, Z 10300. Radio de 2500 m, separación superior a 300 m. No se modifican los eventos originales ni se reutilizan las clases de edificios militares del resto del mapa. Los lugares podrían coincidir con botín, vehículos o eventos. Requieren comprobación sobre el terreno.

La configuración de [Expansion 1.9.88](https://github.com/salutesh/DayZ-Expansion-Scripts/tree/bd99afc/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes) utiliza ROAMING_LOCAL para favorecer recorridos próximos y HALT para guardias y tiradores. No hay barrera física. Chance 1 evita perder zonas en la inicialización, Persist 0 y CanBeTriggeredByAI 0. Activación 400–1500 m (1550 m para mercenarios), retirada a 1800 m y reaparición a los 420 s. Tiradores a 800–1600 m, retirada a 1950 m y reaparición a los 720 s. Espera de retirada de 120 s. El movimiento, las bajas y las condiciones del disparador pueden reducir mucho la población efectiva. Fuera del perímetro aún se pueden activar puestos por distancia.

En una cuadrícula horizontal de 100 m centrada en NWAF, los 1961 puntos dentro del círculo tienen al menos un origen en rango. Se cuentan 11, 9, 7, 6 y 11 en los centros de NWAF, Grishino, Lopatino, Novaya y Cruce de Kabanino. La prueba ignora relieve, visibilidad, jugadores demasiado próximos, bajas, tiempos y cupos. No garantiza encuentros ni seguridad.

## Reloj e informes

La [configuración de Bohemia](https://community.bistudio.com/wiki/DayZ%3AServer_Configuration) permite establecer serverTime y desactivar serverTimePersistent. Se fija 2011/09/20/09/00 dentro del intervalo de la misión oficial. Al desmarcar se recuperan SystemTime y persistencia 1. Los perfiles anteriores adoptan el inicio diurno al aplicarlos con 1.11. Se validan ambas claves antes de escribir. Las partidas y los multiplicadores se mantienen. El reinicio con hora fija también reinicia la fecha de juego, sin recuperar el reloj que había antes de activar la opción.

El informe separa retiradas con efectivos, retiradas con cero, retiradas sin cantidad y grupos eliminados. Usa una sola fuente de eventos para evitar duplicados. Para cierres observados de menos de 24 horas, agrupa marcas HH:MM:SS locales en tramos desde el arranque y muestra el tiempo desde la última aparición fechada. Admite el cruce de medianoche. Cambios del reloj, husos distintos o registros incompletos pueden afectar al cálculo. Actividad IA indica la hora disponible de cada contador. Sin eventos registrados no implica que no quede IA.

## Verificación

47 pruebas de regresión y 7 de aislamiento con Python 3.12. Incluyen geometría, dos presupuestos de IA, selección de patrullas, generación de misión en instalación ficticia, conservación de plazas y mundo, reloj reversible, mapa, recuento de eventos y medianoche. Pendiente en el anfitrión comprobar el reloj efectivo, navegación, cobertura de los puestos, actividad sostenida y coste del servidor y del cliente. Sigue J de PRIMERO-LUNA.txt.

# MongeCo-op 1.10.1 · Duo-NWAF

Se añade un perfil de formato 1.10 independiente del Duo clásico. Combina Chernarus Activo, los dos conjuntos originales y un sorteo conjunto entre cinco aproximaciones al aeródromo y localidades próximas. No cambia la lógica de la misión. La prueba de integración verifica el perfil exportado, la simulación, la aplicación en instalación ficticia con cuentas de prueba, el sorteo único y los equipos en init.c. Siguen pendientes las pruebas de terreno, inventario y servidor de la 1.10.

# MongeCo-op 1.10 · Inicio conjunto y frecuencia de encuentros

## Qué permite afirmar la evidencia

En la configuración histórica revisada, los 49 puntos de los 17 grupos errantes estaban en las franjas X > 12000 o Z < 3550. No hay una serie temporal suficiente de la ruta jugada para atribuir el silencio a una causa única. No se distribuyen datos del anfitrión.

- [PatrolManager](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afc/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/Patrols/PatrolManager.c) evalúa Chance al inicializar la entrada. Una entrada descartada puede faltar toda la sesión. En listas aleatorias se selecciona un punto de partida, no se activa simultáneamente toda la lista.
- [eAIGroup](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afc/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/eAIGroup.c) convierte ROAMING_LOCAL en ROAMING con preferencia local. Los errantes pueden cambiar de localidad. Los locales aprovechan coberturas y destinos próximos, sin una barrera que los encierre. Ninguno garantiza interceptar la ruta humana.
- [Activación y ciclo de vida](https://github.com/salutesh/DayZ-Expansion-Scripts/tree/bd99afc/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/Patrols) en Expansion 1.9.88. Intervienen el anillo de activación, los jugadores demasiado cerca, el cupo de categoría y el global. Para la retirada se considera al líder si está disponible. Con 3000 m y 300 s, un grupo lejano puede seguir ocupando plaza. Tras perder un grupo, 900 s de espera pueden superar el tiempo que pasáis en la zona. Un tiroteo entre facciones o contra infectados es plausible. Una eliminación en el registro no identifica al responsable.

## Comparación repetible

En Desarrollo pulsa Simular con cada perfil. Se cuentan referencias dentro de al menos un anillo de civiles o bandidos, sin altura, visibilidad, sorteo, movimientos, tiempo ni cupos. La malla independiente recorre X de 2500 a 12000 y Z de 4500 a 13500 cada 500 m. La muestra costera usa todos los puntos de referencia. Para Vivo se considera el primer punto de cada lista simulada. La plantilla real puede sortear otro. El catálogo favorece a Activo porque se diseñó junto con sus orígenes.

| Muestra | Vivo | Activo |
|---|---:|---:|
| Interior | 48/380 | 318/380 |
| Costa | 46/49 | 48/49 |
| Centros de inicio | 18/42 | 42/42 |

Activo conserva 3 grupos civiles, 3 solitarios, 2 bandas, 2 militares, 2 guardias y 2 tiradores. Máximos globales de 14 grupos y 27 IA, Persist 0 y activación por IA deshabilitada. Cambia las tres primeras filas a 45 orígenes independientes, probabilidades del 90, 100 y 85 %, activación 450–1450 m, retirada 1850 m y 120 s, reposición 480 s. Militares al 80 %, 600–1550 m, retirada 1950 m y 150 s, reposición 600 s. Puestos y puntería de Vivo sin cambios. Más activadores pueden elevar el coste y el número medio de IA vivas. Vigila también el botín y la repetición de encuentros.

## Inicio y equipo

Los [grupos nativos de Bohemia](https://community.bistudio.com/wiki/DayZ:Player_Spawning_Configuration) rotan por tiempo y pueden reiniciar su contador. El XML carece de una lista de primeras vidas por cuenta y de un compromiso de distancia entre dos personas. Se mantiene la modalidad cercana de 1.9. Para las conjuntas se conserva el XML original y se modifica la posición antes de CreatePlayer en [CreateCharacter](https://github.com/BohemiaInteractive/DayZ-Script-Diff/blob/806f108/scripts/5_mission/mission/missionserver.c) del init.c oficial. Se mantiene el flujo del equipo nativo o individual. Se verifica el hash de la misión gestionada y se recompone desde el original. Para restaurar el original desactiva conjuntamente el inicio especial y los equipos individuales y aplica con copia.

Solo tras archivar storage_1 se crea MongeInicio110.txt en el perfil. El primer nacimiento consume la marca. Se recuerdan hasta cinco identidades en memoria, sin guardarlas en el perfil exportado. No se vuelve a sortear la zona. El reinicio tras el primer nacimiento cierra el grupo. Si nadie ha nacido la marca queda pendiente. No la crees manualmente. Desactivar el inicio conjunto y aplicar cancela la marca pendiente.

Los nombres de las 42 zonas son orientativos. Los centros corresponden a referencias periféricas de mapgrouppos.xml. Los 45 orígenes errantes usan posiciones de eventos de cfgeventspawns.xml, con posibles coincidencias con vehículos o eventos. Ambas listas se comprobaron en las revisiones 814d1ab y 7d5a029 de [Central Economy](https://github.com/BohemiaInteractive/DayZ-Central-Economy). No se colocan humanos deliberadamente en los edificios de referencia. El servidor prueba hasta 32 posiciones por cuenta. Filtra límites, agua, pendiente, zonas peligrosas conocidas de Expansion, [malla peatonal](https://github.com/BohemiaInteractive/DayZ-Script-Diff/blob/806f108/scripts/3_game/ai/aiworld.c), obstáculos, edificios, criaturas y personas próximas. La primera posición deja margen para las demás. El objetivo mínimo de 5 m usa 5,1 m para tolerar redondeos. Si falla el primer puesto se cancela el grupo. Los fallos posteriores solo devuelven esa cuenta al punto nativo. Puede faltar geometría cargada antes de crear al jugador. La malla no certifica una ruta de salida, la ausencia de fuego distante ni los infectados que aparezcan después.

DayZ 1.30.164484, revisión de scripts 128487. [Canteen](https://github.com/BohemiaInteractive/DayZ-Script-Diff/blob/806f108/scripts/4_world/entities/itembase/edible_base/bottle_base/canteen.c) puede adquirir cólera en EEOnCECreate. [ItemBase](https://github.com/BohemiaInteractive/DayZ-Script-Diff/blob/806f108/scripts/4_world/entities/itembase.c) permite asignar agua, llenar al máximo y eliminar agentes. Se comprueba también la salud completa y se descarta la cantimplora si falla la lectura. Se intenta primero la mochila y después el inventario general, al final del conjunto para conservar lo anterior. types.xml comprueba clases, no la distribución de huecos. Falta validar en juego que cabe en ambos conjuntos y que el agua sigue limpia.

## Aceptación

42 pruebas de regresión y 6 de aislamiento con Python 3.12. Cubren edición Tk, mapa con y sin IA, JSON, catálogos, límites, generación de misión, reversión, fallo al crear la marca, preservación de la partida simulada, equipo, informes y aislamiento. No compilan Enforce ni ejecutan DayZ. Sigue H de PRIMERO-LUNA.txt para verificarlo en el anfitrión. La documentación anterior se conserva como historial.

# MongeCo-op 1.9 · Conducta y percepción

## Chernarus Vivo · versión 1.9

Para cambiar solo la IA, usa el desplegable **Patrullas → Chernarus Vivo**. En Producción pulsa antes **Comprobar** y exporta el perfil instalado. El selector mantiene el equipo por jugador, el clima y el reloj. Importar el JSON de ejemplo sustituye el borrador completo, incluidos los equipos. Es posible aplicar las patrullas sin borrar la partida.

| Rol | Grupos | IA por grupo | Puntería | Amenaza | Ruido |
|---|---:|---:|---:|---:|---:|
| Civil | 3 | 1–2 | 5–15 | 200 m | 150 m |
| Bandido solitario | 3 | 1 | 12–30 | 400 m | 300 m |
| Banda organizada | 2 | 2–3 | 12–30 | 400 m | 300 m |
| Militar | 2 | 2–3 | 22–40 | 550 m | 400 m |
| Guardia | 2 | 1–2 | 18–35 | 400 m | 300 m |
| Francotirador | 2 | 1 | 25–45 | 700 m | 300 m |

Los límites son 14 patrullas y 27 IA de cuatro facciones. Civiles y bandidos se mueven por el mapa. Los militares se activan en instalaciones. Guardias y tiradores usan puestos de prueba en el interior. Los tiradores tienen dos listas independientes de posiciones hacia Tisy y el aeródromo del noroeste. Verifica los puestos en el juego. La probabilidad y la distancia de activación limitan los encuentros.

### Personalizar una fila

1. Abre **Facciones y patrullas**. Elige la fila y pulsa **Comportamiento y dificultad**. Hay nueve plantillas, incluidas Superviviente, Mercenario y Escolta. El rol ajusta la conducta. La facción determina las relaciones. Escolta usa formación cerrada y no asigna automáticamente un jugador al grupo.
2. Elige un rol. **Cargar valores del rol** repone sus valores. Prudente, Normal y Veterano escalan los dos límites de puntería por 0,75, 1 y 1,2. Puedes editarlos directamente. La escala de 1 a 100 no es una tasa de aciertos.
3. Ajusta investigación de ruido, amenaza, flanqueo, formación, dispersión, movimiento, respuesta, postura, orientación, daño y saqueo. El valor 1 de daño conserva el multiplicador normal y 0 en resistencia a impactos en la cabeza evita protección adicional. El umbral para tumbarse depende también de las circunstancias y la óptica.
4. Pulsa **Aceptar valores → Actualizar fila → Aceptar lista**. Para otra fila usa Añadir fila. El panel cambia a A medida. Revisa las diferencias, simula y exporta. Los perfiles con controles avanzados requieren 1.9.
5. En **Mapa** revisa los radios de amenaza y de ruido sobre los orígenes. Son distancias máximas orientativas. La línea de visión, los obstáculos, la luz, el volumen y la posición real de los NPC afectan al encuentro.

Para crear tiradores, selecciona Sniper Patrol y elige West, East o Raiders en el cuadro avanzado. Se admite una fila por bando. Todos usan el conjunto Scout. Dentro de cada fila los puestos manuales se reparten entre grupos. Evita repetir puntos entre bandos.

**Visión nocturna** afecta globalmente a Expansion. Deja la casilla desmarcada para conservar la instalación original. Si activas la personalización, el panel guarda los mínimos anteriores de iluminación 0 y 1. Al desmarcar y aplicar se restauran. No se cambia el modo de iluminación. El flanqueo fuera de combate se hereda de Expansion salvo activación expresa por patrulla. El perfil de referencia del anfitrión lo tiene desactivado.

## Cambios técnicos y verificación

Se mantiene el esquema AIPatrolSettings v32 de Expansion 1.9.88. El formato portable 1.9 añade conducta por fila y visión global opcional. Se conservan las plantillas antiguas cuando faltan estos campos. La configuración de noche requiere AISettings v20. Solo se personaliza LightingConfigMinNightVisibilityMeters, se conservan Admins y los demás valores y se guarda el estado local en vision-original.json. Un cambio externo de los mínimos bloquea la siguiente escritura. No compartas archivos del anfitrión. La vista del simulador de AISettings solo muestra los cambios.

Referencia técnica de [patrullas](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/3_Game/DayZExpansion_AI/Settings/Patrols/ExpansionAIPatrolBase.c) y [aplicación dinámica](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/4_World/DayZExpansion_AI/Classes/Patrols/eAIDynamicPatrol.c). Con las reglas de herencia de esta versión, cero no fuerza la desactivación del flanqueo global. Los límites de la interfaz son criterios del panel. Ningún ajuste garantiza una detección, un impacto ni una maniobra.

Se han probado la generación de los roles, los tres niveles, la exportación y lectura, los tiradores por facción, el editor, el mapa, la vuelta al perfil anterior y la recuperación ante fallo de escritura. En una instalación ficticia con la plantilla de referencia se ha reproducido la configuración previa de 23 entradas, generado el nuevo perfil y recuperado los ajustes anteriores. No se ha ejecutado DayZ.

### Prueba pendiente en el anfitrión

1. Exporta el perfil previo con el servidor parado. Registra una ruta base en ciudad y zona militar con el mismo número de jugadores. Guarda el informe y anota los FPS de cliente.
2. Selecciona solo Chernarus Vivo. Comprueba los equipos personales, cuatro facciones, seis categorías y los límites 14/27. Aplica con copia y comprueba en el RPT que se leyeron los ajustes. Revisa Actividad IA.
3. Repite el recorrido con luz y clima similares. Contrasta desplazamiento, investigación de ruido y reacción al contacto visual. Comprueba accesibilidad, orientación y cobertura en los puestos. Evalúa el tiro en posición y los grupos que se separen de su formación.
4. Compara los informes. Si empeora la respuesta, reduce grupos antes de cambiar la puntería. Para probar visión nocturna cambia solo ese parámetro, compara la misma zona de noche y vuelve a desmarcarlo. Para recuperar las patrullas anteriores importa el JSON previo y aplica sin borrar el mundo.

---

# MongeCo-op 1.8 · Integración de patrullas y arranque

## Operaciones de la versión 1.8

- **Aplicar y arrancar** valida los cambios, solicita confirmación, crea una copia, guarda el perfil e inicia el proceso. Al cancelar, el servidor sigue parado.
- **Nueva partida · borrar y arrancar** exige el servidor parado y escribir BORRAR. Guarda una sola copia previa, aplica los ajustes, verifica la copia de storage_1, aparta el mundo y arranca. Si falla la creación del proceso, intenta devolver el almacenamiento original. La configuración aplicada puede quedar activa. Si el proceso llega a iniciarse y falla después, revisa el RPT y usa Restaurar con la copia fechada antes de volver a jugar. Nunca se activa al actualizar el panel.
- **Sniper Patrol** se añade desde Facciones y patrullas. Usa una fila con tantos grupos como tiradores. El panel fija automáticamente equipo, ruta y tamaño. Los tiradores pertenecen a West, esperan en posición y pueden moverse al detectar amenazas. Con orígenes automáticos pueden coincidir. Con puntos manuales el mapa reparte los puestos en listas separadas por grupo. Comprueba sobre el terreno visibilidad, pendiente y cobertura.
- **Black Ops Claux** se elige en Por jugador. Incluye MP5-K con silenciador, M70 con mira de caza, munición, portaplacas, ropa negra, mochila, GPS, telémetro, brújula, herramientas, comida y medicinas. Se usan pantalones cargo, botas de combate y mochila de asalto negros. El cuchillo se guarda en los bolsillos del chaleco si hay espacio. El telémetro lleva su propia pila. Comprueba el cargador interno de la M70, la recámara y los accesorios al nacer.
- **Diagnóstico** muestra las versiones declaradas en mod.cpp, recuento de PBO y esquemas JSON. Los informes distinguen la memoria del RPT de la RAM observada por el panel. Las señales de lectura de configuración y los posibles errores no certifican que la misión esté lista.

Para conservar las patrullas instaladas usa **Comprobar** y edita únicamente **Por jugador**. El ejemplo Duo.json reemplaza el perfil completo por Equilibrado, con Black Ops Claux para el anfitrión y Alex Lobo Solitario VSD para Invitado 1. Introduce los SteamID64 solo en Producción. Los conjuntos se aplican al nacer, sin necesidad de borrar personajes.

## Verificación

Con la plantilla v32 y los ajustes de referencia, el generador reproduce las 23 entradas del JSON de patrullas y el conjunto Scout. Las 15 patrullas y 28 IA son límites del perfil de prueba. Se mantiene la selección independiente entre 49 puntos automáticos con posibilidad de repetición. Se conserva el archivo Scout existente si es válido. Para crear uno nuevo se extrae el conjunto WEAPON que incluye Scout y Mag_Scout_5Rnd de WestLoadout. La óptica depende de las probabilidades del conjunto. El umbral de 150 m no garantiza postura tumbada. La configuración usa HALT, STATIC, SPRINT bajo amenaza y PRONE.

Las pruebas usan procesos simulados. Aún hay que verificar con el juego los dos tiradores, su óptica, la postura, el nuevo equipo en una vida nueva y el arranque combinado. Prueba primero Aplicar y arrancar sin retirar la partida. Busca la categoría Sniper Patrol en el registro de esa misma sesión y comprueba la lectura de AIPatrolSettings. Un proceso activo no garantiza que haya cargado la misión. Para ensayar una partida nueva usa una instalación de prueba y valida también la restauración.

## Historial anterior

# MongeCo-op 1.7 · Equipo individual experimental

## Equipo por jugador

En Desarrollo pulsa **Por jugador…** y configura hasta cinco plazas. El ejemplo [Lobo Solitario](Ejemplos/Lobo-Solitario.json) asigna la VSD al Invitado 1 y deja al resto con Vanilla. Es un perfil completo de Equilibrado. Para conservar vuestros ajustes de partida, cambia solo las plazas desde el panel con la configuración habitual cargada.

En Producción, con el servidor parado, pulsa **Comprobar** antes de editar. En **Por jugador…** elige la plaza de cada uno, escribe su SteamID64 decimal de 17 cifras y selecciona su equipo. Las plazas son etiquetas fijas, independientes del orden de entrada. Las cuentas se asignan manualmente. Elige **Aceptar asignaciones** y **3 Aplicar**. Revisa las diferencias, acepta la copia y arranca. Las vidas existentes conservan el inventario. No hace falta borrar la partida.

Cada plaza admite Vanilla, conjuntos predefinidos y un diseño personalizado. Al elegir **Usar equipo común** hereda el conjunto general. Al volver todas las plazas al equipo común se recupera el init.c anterior y la vía nativa de DayZ. Importar otro perfil reemplaza todas las asignaciones de equipo, pero conserva las cuentas locales. El JSON exportado no incluye identificadores. No compartas la misión generada, identidades.json ni las copias.

**Alex Lobo Solitario · VSD** intenta montar un silenciador normalizado y, si el juego lo rechaza, uno improvisado. Lleva PSO-1-1 con pila. La variante **DMR** usa ACOG 6× y silenciador improvisado. Ambos conjuntos solicitan una FX-45 con mira y silenciador, un cargador montado y dos de reserva por arma, 40 cartuchos sueltos de fusil y 50 de .45 ACP. Comprueba la recámara antes de disparar.

El conjunto combina chaqueta de caza de verano, pantalones marrones, gorro, pasamontañas, guantes sin dedos, botas bajas, mochila de caza y riñonera con un portaplacas verde de bolsillos y funda. Añade GPS con pila, mapa, miel, dos barritas, kvas, cuchillo, mechero, vendas, tetraciclina, dos inyectores de epinefrina, material de reparación y un silenciador improvisado de repuesto. Se prioriza la protección sobre la resistencia máxima. El portaplacas sigue siendo visible. El conjunto completo se vuelve a entregar al nacer tras cada muerte.

## Alcance y validación

El [sistema nativo de Bohemia](https://community.bistudio.com/wiki/DayZ%3ASpawning_Gear_Configuration) sustituye StartingEquipSetup. Cuando hay plazas individuales, el panel desactiva el preset global e inserta la selección por identidad en esa función del init.c de la misión privada. No modifica la misión oficial ni requiere otro mod. Las plazas Vanilla continúan por la rama original. En modo individual el motor asigna los accesorios por compatibilidad y puede elegir otro hombro. Las clases deben existir en db/types.xml. Los diseños especiales con accesorios anidados se eligen como conjuntos cerrados.

Se comprueban las clases y los conjuntos de accesorios de referencia en los datos [DayZ Central Economy](https://github.com/BohemiaInteractive/DayZ-Central-Economy/tree/master/dayzOffline.chernarusplus). Que un objeto exista no demuestra que encaje. El panel verifica el init.c de partida y detecta cambios ajenos después de la aplicación. La comparación de archivos no sustituye la compilación.

Pruebas locales con cuentas ficticias, catálogo de Chernarus, simulador, editor, importación, generación de misión, cambio de variante, retirada, conservación de identidades locales y rechazo de identificadores ausentes o repetidos.

En el anfitrión queda pendiente comprobar el arranque sin errores de script y verificar dos vidas nuevas distintas, en orden de conexión inverso. Revisar inventario, miras, pilas, silenciadores, munición, comida y resistencia. Buscar [MongeEquipo] en script*.log. Fin del conjunto indica que terminó la rutina, no garantiza que todo encajase. Reconectar para verificar que no se reparten duplicados. Si falla, detener el servidor, poner todas las plazas en Usar equipo común y aplicar. Si hay cambios externos en init.c, no sobrescribirlos. Revisar la copia con el anfitrión.

# MongeCo-op 1.6 · Informes y reinicio

## Informes y partidas nuevas

En Producción, inicia el servidor desde el panel y déjalo abierto hasta que termine el proceso. Cada arranque genera un informe, aunque los jugadores salgan y vuelvan a entrar varias veces. Pulsa **Informes** y elige una fecha. Los TXT se guardan en DayZServer/MongeCo-op-Informes, fuera de las copias del mundo. Si cierras el panel antes de tiempo, vuelve a Producción con el servidor parado y las mismas rutas. El informe recuperado será parcial. Evita arrancar por otros medios entre ambas acciones porque podrían mezclarse registros.

**Parar / reiniciar · conservar partida** guía el cierre normal. Para empezar de cero, espera a que termine el proceso, vuelve al panel y usa el botón rojo **Borrar partida y empezar de cero…**. Comprueba la ruta y escribe BORRAR. El panel hace una copia completa, compara nombres y tamaños de los archivos de storage_1 y mueve el original a la carpeta de esa copia. Pulsa Arrancar cuando estés listo. Se retiran los personajes y el mundo persistente de la instancia 1. Se mantienen los mods, los ajustes, los informes y los datos externos a storage_1. Para deshacerlo, para el servidor y usa Restaurar con la carpeta fechada. Se recuperarán también la configuración y las contraseñas de esa fecha. Las copias son privadas y ocupan espacio. Comprueba el disco antes de encadenar ensayos.

El informe usa el perfil guardado, los bytes nuevos de registros del perfil y muestras de RAM del proceso cada 4,5 segundos. El promedio es la media simple de muestras Average server FPS del RPT, incluidos arranque y cierre. La [referencia de Expansion](https://github.com/salutesh/DayZ-Expansion-Scripts/wiki/AI-Performance-Tuning) sitúa la media deseable por encima de 35 con límite de 60. El panel no añade ese límite. Marcar una de cada cinco muestras bajas o una media inferior a 35 es un criterio orientativo propio. No identifica qué causa la carga. Los picos de IA y patrullas son máximos de contadores publicados, no personas únicas. Los eventos cuentan líneas de una sola fuente para evitar duplicados entre registros. La rotación, truncado o registros desactivados pueden producir cifras incompletas.

Validación local con instalación simulada, botones Tk, cierre simulado, registros previos y parciales, cancelación, rechazo de copia incompleta, retirada y recuperación de storage_1. Sin ejecutar DayZ.

Validación pendiente en el anfitrión

1. Arrancar desde el panel con Equilibrado. Jugar 15 minutos juntos, anotar recorrido y hora de encuentros. Cerrar mediante #shutdown. Contrastar el informe con las líneas nuevas del RPT y los contadores de Expansion.
2. Reiniciar conservando la partida. Verificar posición e inventario. Repetir recorrido con Exploración y comparar FPS y patrullas con los mismos jugadores.
3. Solo si el anfitrión quiere una partida nueva, probar primero Cancelar. Después confirmar el borrado en una partida de prueba, verificar la copia, arrancar, comprobar personajes nuevos, persistencia de ajustes e historial. Con permiso para revertir, restaurar la copia con el servidor parado y comprobar el inventario previo.

# MongeCo-op 1.5 · Editor cartográfico

Mapa local opcional en Tkinter. Sin servicios nuevos. Selección de una fila, puntos automáticos o manuales, zoom, cambio de fondo, tres radios y panel de coordenadas. El PDF de 1.4.2 sigue explicando los conceptos básicos. La guía HTML describe el mapa.

## Datos y limitaciones

- Lámina de senderismo aportada por el usuario. Referencia de 1.800 píxeles para 15.360 m, origen gráfico en (22, 22) y eje Z invertido. Se muestra hasta la fila 1.706 del plano. Diferencias orientativas de unos 20–65 m entre nueve símbolos sanitarios leídos visualmente y los edificios de referencia. No es una cota garantizada.
- Vista aérea y coordenadas de referencia de DayZ Central Economy 814d1ab. La estimación de Desarrollo agrupa puntos fresh cercanos. Se incluyen 17 grupos y 31 edificios militares de cuatro clases. Las posiciones de objetos dependen de la misión. Producción usa plantilla.json o la plantilla inicial y mapgrouppos.xml cuando está disponible. Si se edita la misión a mano fuera del panel, el dibujo puede diferir de lo ya aplicado.
- El mapa representa los orígenes previstos del borrador. Cada punto manual genera un candidato de un waypoint X, 0, Z sin dispersión ni objeto, conservando el comportamiento y los límites de la fila. Expansion resuelve la altura al colocar la patrulla. No se garantiza una superficie segura. Los radios en el plano son horizontales y aproximados. Hasta 200 puntos por fila y 2.000 por perfil.
- Verificación simulada de ambos fondos, conversión, desplazamiento de puntos, retorno a automáticos, conservación de puntos en JSON, coordenadas en formatos de texto y vector, y aplicación en misión ficticia. No se inició DayZ. Pendiente comprobar emplazamientos, carga y fluidez en el equipo anfitrión.

# MongeCo-op 1.4.2 · Guía de IA rondadora

Se corrige el cálculo nocturno mostrado al simular perfiles A medida. El archivo de servidor ya se generaba con el multiplicador correcto. Añade el tutorial PDF y el ejemplo Frontera-Guardias. Se verificaron los límites del ejemplo en Desarrollo. Requiere siete orígenes errantes, un tipo de edificio militar y los equipamientos de las facciones, incluido PoliceLoadout. El comportamiento en partida sigue pendiente de prueba. La actualización no aplica ninguna configuración.

# MongeCo-op 1.4.1 · Actualización en la misma carpeta

El protocolo vigente es PRIMERO-LUNA.txt del ZIP recibido. Sustituye cualquier instrucción histórica de instalar el panel aparte. Se conserva la ubicación activa y se respaldan los archivos afectados. El formato portable sigue siendo MongeCo-op/1.4.

# MongeCo-op 1.4 · Administración y patrullas

## Estado de la entrega

En la 1.3 RC2 los jugadores confirmaron acceso local y desde Internet. La 1.4 se ha probado sin iniciar DayZ. Sigue pendiente verificar en el anfitrión el arranque con perfiles a medida, las relaciones en juego, la parada y la lectura de sus registros reales. Las secciones de versiones anteriores son históricas.

- Biblioteca con Exploración, Equilibrado, Intenso, Frontera y Sin patrullas. Se admite JSON portable MongeCo-op/1.4 y ensayos 1.3. Desarrollo simula. Producción comprueba la plantilla 32 y los equipamientos de las facciones activas antes de hacer copia y escribir.
- Editor de seis facciones existentes, filas independientes y recuento de máximos. El panel limita cada fila a 1–100 patrullas, 1–20 IA por patrulla y 1–100 % de probabilidad. Hasta 100 filas y 200 patrullas errantes en el borrador. Son límites de entrada del editor. La misión real puede admitir mucho menos. No se ha medido la capacidad del servidor. Probabilidad cero se representa eliminando la fila.
- Cálculo de techos por categoría y Global. Cada fila errante requiere al menos tantos orígenes como patrullas. Cada fila local requiere un tipo de edificio militar independiente. La distribución reparte los orígenes sobrantes proporcionalmente. Conservar plantilla.json permite deshacer la selección. Los orígenes de ejemplo del simulador no se exportan.
- Actividad IA consulta el último MiB de registros ExpLog, script o ADM en el perfil. Elige el archivo reciente con datos, muestra últimos valores, no suma bajas históricas y no estima contadores ausentes. Los valores son eventos de Expansion 1.9.88, no un censo continuo. Solo se sigue el proceso iniciado desde ese panel.
- Separación de cierre de aplicación, vuelta a Desarrollo y parada guiada. El reinicio se ofrece una vez terminado el proceso. Se mantiene la administración en el chat de DayZ.
- Pruebas automatizadas con ficheros ficticios y la referencia oficial de Chernarus. Incluyen importación y exportación por interfaz, validación de perfiles y rechazo de orígenes insuficientes, archivos de ejemplo, lectura de actividad simulada, reinicio simulado, aislamiento, copias y recuperación. No se ha ejecutado el servidor.

## Prueba de aceptación de la 1.4

1. Sigue PRIMERO-LUNA.txt y conserva la copia del mundo y el perfil previo. Primero arranca sin cambiar ajustes.
2. Confirma la entrada de ambos jugadores y contrasta Actividad IA con las últimas líneas de ExpLog. Verifica los contadores por categoría tras recorrer la costa y un área militar.
3. En una sesión de prueba, detén desde el chat y comprueba el estado del asistente. Compara, importa y aplica Frontera. Verifica Global 8 y las dos categorías Bandidos_2 y Bandidos_3. Comprueba en juego los encuentros y mide FPS y RAM.
4. Si el resultado no convence, detén y aplica el JSON previo. Restaurar el mundo completo también revierte la progresión. Resérvalo para incidentes que lo justifiquen.

---

## Histórico de MongeCo-op 1.3 RC2 · Desarrollo y Producción

Se incluye el simulador local y se mantiene la versión de servidor como candidata a validación real. La referencia de compatibilidad sigue siendo la de 1.2 RC1.

## RC2 · Primer arranque

DayZ informó de que no encontraba MongeCo-op/serverDZ.cfg pese a existir el archivo. El panel ahora verifica que puede abrirlo y que no está vacío. Pasa a -config una ruta absoluta nativa. Se conserva el argumento de perfiles que ya permitió generar el RPT. No se mueve la misión ni se regenera la clave.

Se comprueba con un proceso simulado la construcción del argumento con espacios y paréntesis. Está pendiente verificar que DayZ acepte la ruta en el anfitrión. Si persiste el fallo, recoger solo la línea de error de configuración y el valor anonimizado de -config en el nuevo RPT. No compartir el contenido del CFG.

## Cambios y comprobaciones

- El panel siempre abre en Desarrollo. Solo el cambio explícito y confirmado a Producción inicia la detección de Steam. Ningún cambio de modo arranca el servidor. El seguimiento del proceso real bloquea el retorno mientras siga activo el servidor iniciado desde esa ventana.
- El simulador comparte los generadores de patrullas, aparición, lluvia, equipo y reloj. Emplea plantillas mínimas de ejemplo en memoria. Los límites son teóricos. El catálogo del editor en Desarrollo solo cubre los conjuntos incluidos. En Producción se lee types.xml.
- Guardar ensayo conserva únicamente las opciones de Desarrollo en un JSON fechado. Recuperar ensayo vuelve a generar las vistas. Las copias del mundo siguen siendo exclusivas de Producción.
- Para reproducir la prueba local sin juego, abre Panel.pyw y sigue el apartado Modos de LEEME.html. Comprueba que Intenso da 10 grupos y 26 IA, que el valor 0 para el reloj se rechaza y que al recuperar un ensayo anterior cambian los resultados. Cancela el paso a Producción y comprueba que sigues en Desarrollo.
- En el repositorio, ejecuta `py -3 -B pruebas_modos.py` para las tres pruebas de simulación, copias e interfaz. Se bloquean por prueba las llamadas a sockets, procesos externos, Steam y operaciones reales del servidor. La transición de interfaz usa detección de Steam sustituida y no ejecuta DayZ. Las siete pruebas de regresión de `pruebas.py` usan archivos de la misión oficial y recursos de servidor ficticios.
- Pendiente en el anfitrión personal el protocolo de juego, red y persistencia de la sección histórica. Antes de seguirlo abre Producción y confirma. Para migrar desde 1.2 conserva las rutas y el mundo en su ubicación, actualiza los archivos del panel en su carpeta habitual, selecciona las carpetas existentes y crea copia con el proceso parado. No repitas Preparar.

---

## Histórico de MongeCo-op 1.2 RC1 · Informe técnico y pruebas de aceptación

28 de diciembre de 2026 · Chernarus · Windows 11 · 1–5 personas

**Decisión**. Candidata para un ensayo local en el equipo anfitrión. La partida persistente debería empezar tras verificar recuperación, equipo y acceso. Para la primera sesión recomiendo Equilibrado, equipo vanilla, día ×4 y noche adicional ×2. El equipo militar sirve para pruebas y sesiones de combate. Recibirlo en cada vida reduce el coste de morir y permite acumular material recuperando cadáveres.

## Revisión de 1.1 y cambios

- **Panel.pyw** centraliza rutas, opciones y acciones. Conservamos Tkinter y la biblioteca estándar. Se añaden selector, editor y previsualización nocturna. Comprobar recarga los ajustes guardados y descarta cambios pendientes. El seguimiento del proceso solo cubre el iniciado en esa sesión. La RAM de tasklist es memoria residente. El formato de los FPS del RPT debe contrastarse con el registro real. Las copias síncronas pueden dejar la ventana sin responder temporalmente.
- **motor.py** separa la misión del original, comprueba los cuatro directorios de Workshop, PBO y claves públicas y usa perfiles propios. No verifica la integridad de cada PBO ni su versión. Las claves compartidas en DayZServer/keys quedan fuera de las copias. Emplead una instalación dedicada. Preparar ahora monta la misión en una carpeta temporal antes de colocarla. Un fallo posterior a copiar las claves puede dejarlas instaladas.
- **Integridad**. En 1.1 aplicar escribía varios archivos por separado y restaurar intercambiaba una carpeta antes de preparar la otra. Ahora se valida antes de escribir, se hace copia, se revierten las escrituras ante excepciones y se preparan ambas carpetas antes de intercambiarlas. No hay garantía ante corte eléctrico, doble apertura del panel, falta total de espacio o fallo del propio retroceso. Usad una sola instancia y dejad espacio para dos copias adicionales. La marca completa acredita que acabó la copia, sin verificar hashes ni la coherencia interna de la base de datos.
- **IA**. La 1.1 invertía la misma lista de orígenes para bandidos, lo que permitía choques sistemáticos con civiles. Ahora se reparten las entradas de la plantilla original. El primer arranque conserva los puntos vanilla que Expansion agrupa para generar rutas. El radio de activación de 350–2.000 m, la retirada a 3.000 m y los tiempos de 900/300 s son ajustes de partida, sujetos a la lógica de Expansion. Puede haber poco tráfico en el interior. Los militares se seleccionan por MilitaryRoaming y edificios Land_Mil_ con ROAMING_LOCAL. No se reinterpretan sus coordenadas relativas como posiciones del mapa.
- **Límites**. Los cálculos de 1.1 eran correctos. Además del límite por categoría se aplica Global. Exploración suma 2×2 + 1×3 + 1×3 = 10, Equilibrado 3×2 + 3×3 + 2×3 = 21 e Intenso 4×2 + 3×3 + 3×3 = 26. Son máximos calculados para estas patrullas. El límite se aplica a grupos y el tamaño se sortea. Chance 0,8 no equivale a un 80 % de probabilidad de encontrar IA. Los valores máximos de puntería 0,20 / 0,32 / 0,44 tampoco son porcentajes de impactos. Se elimina la recarga ilimitada en las patrullas generadas.
- **Alcance**. Aplicar reemplaza TODA la lista de patrullas y sus categorías. Quedan fuera guardias estáticos, accidentes y otras patrullas predeterminadas. Se conserva plantilla.json para regenerar perfiles. Solo se admite el esquema 32 contrastado. m_Version mide el formato, no la compilación. Si cambia Workshop, comparad también valores y rutas con una instalación limpia de ensayo. No editéis el número de versión para forzar la aplicación.
- **Apariciones y lluvia**. En Chernarus hay 11 grupos fresh en la referencia consultada. Se mantiene una posición por grupo, cuadrícula 130×130 y densidad 7. El contador mide reinicios del temporizador. Se configura 1 para intentar cinco minutos desde la primera aparición del grupo. La rotación es global y las restricciones ambientales pueden separar al equipo. No se cambian las secciones de viaje ni se mueve a supervivientes. Se eleva el umbral de nubosidad de 0,60 a 0,75 y se baja el máximo de lluvia de 1 a 0,8. Activar el XML habilita todo el fichero meteorológico y mantiene reset=0. El efecto estadístico requiere observación.
- **equipo.py** genera un único objeto JSON por preset activo con huecos, accesorios y carga. Se usa PlayerData.spawnGearPresetFiles y se activa el fichero completo cfggameplay.json. Con Vanilla se desactiva y queda inerte el JSON del último equipo. No modifiqué init.c. No hay selección individual en el juego. La asignación por identidad o una pantalla de elección exigiría lógica adicional. El catálogo de economía incluye objetos que no se pueden llevar y omite algunas clases. Se pueden escribir clases manualmente.
- **LEEME.html y Prompt-ChatGPT.txt**. Actualizados los pasos y el texto duplicado. El botón HTML copia el mensaje y ofrece selección manual si el navegador bloquea el portapapeles. La guía de un router de otro modelo no debe aplicarse a ciegas. El estado de Conexión Plus, la IPv4 pública y el router siguen sin confirmar. No se configura la red desde el panel.

## Evidencia y límites

Se revisaron los cuatro archivos de la distribución original. Referencias primarias consultadas para esta candidata, sin garantía de que Steam mantenga las mismas compilaciones al instalar.

- [Notas estables de PC](https://dayz.com/article/general/dayz-badlands-out-now/dayz-steam-patch-notes) · referencia 1.30.164484, actualización 6. [Chernarus oficial](https://github.com/BohemiaInteractive/DayZ-Central-Economy/tree/7d5a029/dayzOffline.chernarusplus) · cfgGameplay 123.
- [Servidor](https://community.bistudio.com/wiki/DayZ:Server_Configuration), [apariciones](https://community.bistudio.com/wiki/DayZ:Player_Spawning_Configuration), [equipo inicial](https://community.bistudio.com/wiki/DayZ:Spawning_Gear_Configuration) y [ajustes de juego](https://community.bistudio.com/wiki/DayZ:Gameplay_Settings).
- [Dependencias](https://steamcommunity.com/sharedfiles/filedetails/?id=2792982069) y [cambios de Workshop](https://steamcommunity.com/sharedfiles/filedetails/changelog/2792982069). [Expansion 1.9.88, rama release](https://github.com/salutesh/DayZ-Expansion-Scripts/tree/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/3_Game/DayZExpansion_AI) · Factions, Enums y Settings/Patrols. [Límites de patrullas](https://github.com/salutesh/DayZ-Expansion-Scripts/wiki/%5BServer-Hosting%5D-AI-Load-Balancing).
- [DIGI](https://www.digimobil.es/servicios-adicionales) ofrece Conexión Plus por 1 €/mes en la consulta realizada. Verificad condiciones con el titular antes de contratar.

**Verificado localmente**. Seis pruebas con Python 3.7 y Tk 8.6. Construcción oculta de la interfaz, lectura de XML y JSON de la misión oficial, existencia de las clases predefinidas en 2.389 entradas de types.xml, generación de perfiles, validación de parámetros y vuelta a Vanilla. Se recomienda repetir en Python 3.12 o posterior.

**Simulado**. Ejecutable y mods vacíos, loadouts ficticios y plantilla de IA mínima v32. Se probó el retroceso tras un error al escribir patrullas y tras fallar el segundo intercambio al restaurar. Se omite la comprobación real de procesos en estas pruebas. En el repositorio se ejecutan con `py -3 -B pruebas.py RUTA_DE_LA_MISION_OFICIAL`.

**Pendiente**. Steam, firmas, lectura efectiva de los archivos por DayZ y Expansion, funcionamiento interactivo, capacidad del inventario, persistencia, balance, FPS y red real. No se ha iniciado DayZ Server ni instalado servicios.

## Protocolo en el PC personal del anfitrión

Anotad por prueba fecha, versión de servidor y mods, perfil, personas, zona, duración, resultado esperado y observado, errores y decisión. Conservad registros localmente. Compartid solo fragmentos anonimizados.

1. **Preparación**. Sin reenvíos de puertos, comprobar las descargas y espacio libre. Si existe mundo, cerrarlo, copiarlo también fuera de la instalación y ensayar en un entorno separado. Nunca repetir Preparar sobre una partida. Para migrar desde 1.1, actualizar el panel en su carpeta habitual, elegir las rutas anteriores, Comprobar y crear copia antes de Aplicar. Se admite el formato antiguo de tres ajustes. Una plantilla antigua conserva sus rutas reducidas. Para obtener todas las rutas, ensayar con una instalación limpia separada.
2. **Arranque vacío**. Preparar una sola vez. Arrancar y esperar a la carga completa. Revisar RPT y script, confirmar que se generan AIPatrolSettings.json v32 y los tres loadouts. Cerrar ordenadamente y esperar a que desaparezca el proceso. Ante errores de scripts, firmas o plantilla, detener la prueba y conservar el primer error.
3. **Referencia local**. Aplicar Equilibrado con Vanilla. Arrancar y conectar a 127.0.0.1 UDP 2302. Comprobar que se rechaza una contraseña incorrecta y se acepta la correcta. Registrar 10 minutos sin combate y 30 minutos entre ciudad e instalación militar. Tomar cada minuto FPS del servidor, FPS del cliente, RAM y tirones. Comparar con Exploración en la misma ruta si hay degradación sostenida. Priorizar estabilidad antes de Intenso.
4. **Persistencia y recuperación**. Anotar posición e inventario, dejar un objeto duradero en un contenedor persistente y cerrar con #shutdown desde la sesión administradora. Crear copia A, reiniciar, comprobar el estado, cambiarlo y guardar B. Restaurar A con el proceso cerrado y confirmar posición, inventario, contenedor y perfil. Volver a B si procede. Ante cualquier pérdida inexplicada, no comenzar la campaña.
5. **Equipo y muerte**. Usar personajes de prueba. Probar cada conjunto y uno personalizado. Tras Aplicar y reiniciar, un superviviente debe mantener sus cosas. Al morir, comprobar prenda por prenda, accesorios, cargadores y capacidad. Verificar que se puede cargar y usar el arma. No asumir recámara cargada. Volver a Vanilla y comprobar una vida nueva.
6. **Tiempo y clima**. Con ×4 y ×2 cronometrar 10 minutos reales a pleno día y otros tantos de noche, lejos de las transiciones. Se esperan unos 40 y 80 minutos de juego respectivamente. Usar un reloj del juego. Comprobar continuidad de la hora al reiniciar. Anotar duración e intensidad de la lluvia durante varias sesiones comparables.
7. **IA**. Confirmar desplazamiento de errantes, presencia militar junto a barracones, reacción de civiles sin provocación, hostilidad de asaltantes y saqueo si surge la oportunidad. Usar registros de Expansion cuando estén disponibles para contrastar grupos simultáneos por categoría. Si faltan contadores, dejar los máximos como no verificados. Repetir en el interior y con jugadores separados.
8. **Internet**. Solo después de validar localmente, confirmar modelo, IPv4 WAN y posible doble NAT. Seguir LEEME con autorización del titular. Probar con el invitado desde otra red. Registrar acceso, desconexión y reconexión. Retirar reglas innecesarias. Si no hay IPv4 pública utilizable, aplazar el ensayo remoto directo.
9. **Cooperación**. Con dos personas y personajes nuevos, ensayar al menos diez parejas, alternando entrada simultánea, +2 y +4 minutos. Registrar distancia inicial estimada por referencias del mapa, mediana y proporción entre 50 y 150 m. Añadir controles a +6 minutos y con un superviviente guardado. No exigir separación tras cinco minutos. Verificar que nadie es teletransportado y que se mantiene el fuego amigo en una prueba acordada. Repetir con hasta cinco personas cuando estén disponibles.

**Salida**. Exigir dos arranques limpios, restauración reproducible y acceso local y remoto antes de declarar operativa la partida compartida. En caso de fallo detener el servidor, conservar registros, restaurar la copia previa y usar el panel anterior si corresponde. Una copia no revierte versiones de Steam, claves públicas ni reglas de red.

**Siguiente iteración**. Primero medir encuentros y coste de IA y separar la aplicación de ajustes para conservar cambios manuales. Después añadir series de FPS y memoria, copias programadas con parada controlada y economía de botín basada en datos. Posponer progresión persistente de IA y selección individual hasta validar el equilibrio de las nuevas vidas.
