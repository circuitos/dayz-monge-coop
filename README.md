# MongeCo-op 1.17

Abre [la guía](MongeCo-op/LEEME.html) en el navegador. Consulta [auditoría, cambios y pruebas](MongeCo-op/AUDITORIA.md). El panel abre siempre en **Desarrollo**, con simulación local sin Steam ni servidor. Solo en el PC anfitrión elige **Pasar a Producción…** para administrar la instalación real.

Las pruebas de modos se ejecutan con `py -3 -B pruebas_modos.py`. Para las pruebas de regresión usa `py -3 -B pruebas.py RUTA_DE_LA_MISION_OFICIAL`. Por defecto se ejecutan 60 pruebas sin ventanas. Añade `--interfaz` a ambos comandos solo fuera de una partida para incluir las doce pruebas gráficas. La prueba de Livonia necesita `dayzOffline.enoch` junto a la misión indicada. Si el lanzador py no está disponible, utiliza el ejecutable de Python 3.12. Sigue pendiente la validación real en el anfitrión.

[Protocolo de Luna](MongeCo-op/PRIMERO-LUNA.txt) · [Perfiles de ejemplo](MongeCo-op/Configuraciones). Actualiza siempre en la carpeta activa de Panel.pyw según PRIMERO-LUNA.txt. Una actualización del panel no necesita volver a preparar una misión existente. Para compartir una partida envía solo el JSON exportado.

[Tutorial de IA rondadora](MongeCo-op/Guia-IA-rondadora.pdf) · [Ejercicio resuelto](MongeCo-op/Ejemplos/Frontera-Guardias.json)

## Black Ops Claux · AK · 1.17

[Descargar ZIP completo 1.17](entregas/MongeCo-op-1.17-ES.zip) · [Dúo con AK y CQC](MongeCo-op/Ejemplos/Duo-AK.json) · [Pruebas del apartado P](MongeCo-op/PRIMERO-LUNA.txt)

En **Por jugador…** elige **Black Ops Claux · AK**. El KA-74 lleva silenciador, mira PSO-1 con pila y tres cargadores de 45 cartuchos, uno montado y dos de reserva. Se mantienen el MP5-K y el equipo negro. **Black Ops Claux** conserva la Tundra.

Prueba **Duo-AK.json** en Desarrollo. Asigna AK al anfitrión y CQC al primer invitado. Para conservar una partida, con el servidor parado pulsa **Comprobar**, exporta el perfil y cambia solo la plaza de Claux. Revisa los cambios y aplica con copia. El equipo se entrega en la siguiente vida nueva. No hace falta borrar la partida.

## Botín variado e informes · 1.16

[Descargar ZIP completo](entregas/MongeCo-op-1.16-ES.zip) · [Prompt de Luna](MongeCo-op/Prompt-ChatGPT.txt) · [Pruebas del apartado O](MongeCo-op/PRIMERO-LUNA.txt)

**Actualización**. Cierra el panel tras la parada acordada. Actualiza en la misma carpeta. En Producción pulsa Comprobar, exporta y aplica el perfil instalado con copia. No pulses Preparar ni Nueva partida. Las filas A medida mantienen sus ajustes. Comprueba en Informes si quedan excepciones o fallos de cierre.

En Perímetro de Guerra se mantienen los 20 grupos y 40 IA. También conservan sus cupos la variante de 28 y Swarog. Las patrullas móviles armadas caminan e investigan ruidos hasta 180–360 m según su rol. Militares y mercenarios avanzan agachados en formación y pueden flanquear hasta 300 y 260 m respectivamente. Las zonas imán pueden enviar un solo grupo cada 120 s y priorizan edificios accesibles próximos al destino. Expansion decide la ruta y la cobertura. Los informes distinguen destinos de edificio, muestras bajo techo y uso de cobertura.

**Botín IA ligero**. El suplemento elige entre 66 suministros y evita repetir los últimos 12 colocados en el servidor. Hay fruta, carne ahumada, Brisket Spread, comida para perros, alcohol, desinfectante y hasta un bate de béisbol. El máximo sigue siendo tres extras por IA. La exclusión de repeticiones no afecta al equipo original de Expansion ni a la munición.

**Munición**. El 70 % de las tiradas intenta una reserva compatible con el arma de la IA. Un 25 % busca munición suelta entre 13 tipos con igual peso, incluido el .45 ACP. Si falla la reserva compatible se intenta la suelta. El 5 % restante no añade munición. Las reservas llevan del 50 al 100 % de su capacidad. El espacio, el consumo y los daños condicionan lo que se recupera.

**Informes**. El selector muestra la hora de inicio y fin, también para los informes anteriores que incluyen duración. Los informes recuperados sin cierre conocido lo indican. Los nombres de archivo conservan la hora de inicio. El nuevo informe cuenta cartuchos y tipos de suministros añadidos.

## Lobo Solitario y accesos rápidos

[Descargar la distribución](entregas/MongeCo-op-1.16-ES.zip) · [Alex como anfitrión](MongeCo-op/Ejemplos/Alex-CQC.json) · [Dúo con Claux](MongeCo-op/Ejemplos/Duo-CQC.json) · [Mensaje para Luna](MongeCo-op/Prompt-ChatGPT.txt)

VSD, DMR y CQC equipan mochila de asalto verde, casco táctico, masilla epoxi y una pila de 9 V suelta además de las montadas. CQC combina AUR AX con ATOG 6×48 y silenciador (60 montadas y dos reservas de 30) y USG-45 con Combat Sights, pila y silenciador (25 montadas y dos reservas de 25). Lleva 40 cartuchos sueltos de 5,56 y 50 de .45. Comprueba las recámaras.

**Atajos 1–8** se activa por defecto al aplicar. En cada vida humana nueva solicita 1 cuerpo a cuerpo, 2 corta o subfusil, 3 larga, 4 vendas, 5 brújula, 6 GPS, 7 comida y 8 cantimplora según los objetos y huecos disponibles. Una reconexión conserva la distribución manual. Verifica los accesos en el cliente según N de PRIMERO-LUNA.txt.

Los ejemplos completos seleccionan Perímetro de Guerra en Chernarus. Para conservar una instalación, con el servidor parado pulsa Comprobar, exporta el perfil y cambia solo Por jugador y Atajos. Revisa y aplica con copia. Para una prueba individual independiente sigue la primera instalación de la guía, usa Alex-CQC y pon tu SteamID64 solo en la plaza Anfitrión de Producción. Conecta en local a `127.0.0.1:2302` con los cuatro mods. No necesitas abrir el router. La partida de Claudio sigue en su ordenador.

## Presión constante y Livonia · 1.13

[ZIP completo](entregas/MongeCo-op-1.13-ES.zip) · [Dúo en Livonia](MongeCo-op/Ejemplos/Duo-Livonia.json) · [Prompt de Luna](MongeCo-op/Prompt-ChatGPT.txt)

**Partida existente**. Con el servidor parado usa Comprobar, exporta el perfil y pulsa Aplicar con copia. El script nuevo no se instala hasta aplicar. No borres la partida.

- **El aeródromo se rellena**. Expansion bloqueaba el origen de una patrulla eliminada mientras quedaran sus cadáveres y hubiera jugadores a menos de 1800 m. El script suelta esas bajas y el origen vuelve a estar disponible a los 30 s en los perímetros y a los 45 s en el resto. Los tiradores tardan más. Los cuerpos se quedan en el suelo hasta 20 min. El perímetro tiene seis orígenes más, próximos a la pista.
- **Zonas imán de combate**. En la 1.15 se limita el desplazamiento a una patrulla en ruta. Consulta la [auditoría](MongeCo-op/AUDITORIA.md).
- **Flanqueo activo** en todas las patrullas móviles.
- El objetivo del 25–32 % de la 1.13 se retiró en la 1.15.
- **Brújula sin pilas** en Alex Lobo Solitario VSD y DMR.

| Livonia | Tope de grupos | Tope de IA |
|---|---:|---:|
| Livonia Densa · todo el mapa | 22 | 46 |
| Perímetro de Swarog · radio de 2,5 km | 22 | 47 |

Elige **Mapa → Livonia**. Necesita `mpmissions/dayzOffline.enoch` y se prepara una vez como partida nueva. Tiene mundo, perfil, copias e informes propios. Chernarus se conserva y puedes alternar con el servidor parado. El aeródromo de Lukow tiene gas permanente en los datos oficiales, por lo que el punto caliente está entre Swarog y Nadbór. Los pasos están en [la guía](MongeCo-op/LEEME.html) y en L del [protocolo de Luna](MongeCo-op/PRIMERO-LUNA.txt).

Los perfiles **A medida** guardados conservan sus tiempos y su flanqueo hasta que los edites.

## Botín y regreso al origen · 1.12

[ZIP 1.12](entregas/MongeCo-op-1.12-ES.zip) · [Dúo con recuperación NWAF](MongeCo-op/Ejemplos/Duo-Regreso-NWAF.json) · [Prompt de Luna](MongeCo-op/Prompt-ChatGPT.txt)

**Partida existente de la 1.11**. La misión anterior aplicaba el equipo en cada vida y guardaba el puesto solo en memoria. Tras la parada acordada, usa Comprobar, exporta el perfil y abre Aparición humana. En modo conjunto marca volver al origen y elige NWAF en «Partida existente sin origen guardado». Revisa y aplica con copia. El primer regreso seguro cerca del aeródromo fija el punto para todos los nuevos personajes. No recupera la coordenada histórica ni mueve personajes vivos. No pulses Nueva partida.

En mundos nuevos el primer puesto válido se guarda para los miembros admitidos del grupo. Al morir se intenta ese punto, después alternativas hasta 150 m y, si fallan los controles de seguridad, el nacimiento nativo. Conserva en privado MongeOrigen112.json junto con la partida.

**Botín IA** está activo por defecto al aplicar. Intenta añadir reservas de las armas, agua o comida y útiles aleatorios a cada IA de patrulla. La 1.12 buscaba ocupar un 50–65 % de las casillas útiles y la 1.13 un 25–32 %. El espacio, el consumo y los daños influyen en lo que encontrarás. Tras parar revisa Informes → BOTÍN Y REGRESO y sigue N en el protocolo de Luna.

## Perímetro de Guerra · 1.11

[Perfil Duo-Perimetro.json](MongeCo-op/Ejemplos/Duo-Perimetro.json) · [Mensaje para Luna](MongeCo-op/Prompt-ChatGPT.txt) · [Protocolo de instalación y pruebas, apartado J](MongeCo-op/PRIMERO-LUNA.txt)

| Patrullas | Tope de grupos | Tope de IA |
|---|---:|---:|
| Perímetro de Guerra · 28 | 15 | 28 |
| Perímetro de Guerra | 20 | 40 |

Ambos perfiles sitúan 34 orígenes, 28 antes de la 1.13, en un radio de 2,5 km del NWAF. Hay civiles, bandidos, militares West y East, guardias, mercenarios y tiradores West. El mapa abre centrado en el sector y muestra cuántos orígenes quedan en rango al pasar el cursor. Las patrullas pueden salir al desplazarse o combatir. Lejos del sector habrá poca actividad.

Para probarlo con la partida actual, pulsa **Comprobar**, exporta lo instalado y cambia solo **Patrullas**. Empieza por 28 y compara con 40 en la misma ruta. Verifica los equipos, la casilla del reloj y la copia antes de aplicar. El informe separa retiradas con efectivos, limpiezas con cero y grupos eliminados. Consulta los tramos de diez minutos y la hora del último contador.

**Arrancar a las 09:00** viene marcado por defecto, también en perfiles antiguos. Aplicar configura cada arranque para el 20 de septiembre a las 09:00. El ciclo día/noche sigue avanzando. Desmarca la casilla y aplica para volver al reloj persistente. Actualizar solo el panel conserva la configuración instalada.

El ejemplo Dúo incluye la variante de 40 y conserva los dos equipos y cinco destinos de Duo-NWAF. Importarlo reemplaza el borrador completo. El sorteo conjunto solo se activa al empezar un mundo nuevo. No hace falta retirar la partida para probar patrullas ni reloj.

## Dúo en el noroeste · 1.10.1

[Descargar Duo-NWAF.json](https://raw.githubusercontent.com/circuitos/dayz-monge-coop/main/MongeCo-op/Ejemplos/Duo-NWAF.json) · [Prompt para Luna](MongeCo-op/Prompt-ChatGPT.txt)

El perfil funciona también con la 1.10 original. Importa **Ejemplos/Duo-NWAF.json** para usar Chernarus Activo con Black Ops Claux para Claudio (Anfitrión) y Alex Lobo Solitario VSD para Alex (Invitado 1). Conserva día ×4, noche adicional ×2 y lluvia reducida. Duo.json sigue siendo el ejemplo clásico.

En un mundo nuevo se sortea una zona común entre NWAF, Grishino, Lopatino, Novaya Petrovka (Novaya) y Kabanino (Cruce de Kabanino). Objetivo de 9 m desde el primer puesto, ventana de 300 s y radio de 150 m. En Producción exporta antes los ajustes actuales y comprueba las cuentas locales. Aplicar conserva las vidas existentes. Solo inicia un mundo nuevo si queréis empezar de cero.

## Inicio y encuentros · versión 1.10

En Desarrollo importa [Inicio interior](MongeCo-op/Ejemplos/Inicio-interior.json) para simular una elección compartida entre cinco localidades. El ejemplo reemplaza todo el borrador. Para conservar los equipos personales en Producción pulsa **Comprobar**, exporta el perfil instalado y cambia solo los controles deseados.

- **Patrullas → Chernarus Activo** conserva los límites de Vivo de 14 grupos y 27 IA. Distribuye 45 orígenes errantes y acorta las esperas. Se puede aplicar sin borrar el mundo. En la malla interior de prueba, 318 de 380 puntos entran en algún anillo errante frente a 48 con Vivo. La [auditoría](MongeCo-op/AUDITORIA.md) detalla las limitaciones y la comparación costera.
- **Aparición humana** ofrece Vanilla, Cercana, Conjunta y Conjunta en ubicación. En las conjuntas prueba 9 m desde el primer puesto, 300 s y 150 m de radio. Selecciona destinos entre 42 zonas, añade una categoría o usa **Marcar en mapa**. Acepta mapa e inicio. Los rombos señalan centros, el ámbar señala activación posible y el rojo un cruce con un origen o amenaza conocida.
- **Solo Nueva partida habilita el grupo inicial**. Requiere archivar el mundo y los personajes. El primer nacimiento consume una marca local. Se intenta un puesto por cuenta para hasta cinco personas, con retorno al punto nativo si no hay terreno válido. El regreso de los miembros registrados persiste tras reiniciar. No se teletransportan supervivientes. No se necesita un mundo nuevo para actualizar la aplicación.
- **Alex Lobo Solitario VSD y DMR** intentan añadir al final una cantimplora llena, con agua limpia, salud completa y sin agentes. El informe de sesión distingue eliminaciones de retiradas. Sigue pendiente validar la compilación, los huecos de inventario, el terreno y la frecuencia real de encuentros con Claudio.
- [Mensaje para Luna](MongeCo-op/Prompt-ChatGPT.txt) y [protocolo de actualización y pruebas](MongeCo-op/PRIMERO-LUNA.txt). Conserva la carpeta activa y evita instalar otra copia.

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

**Visión nocturna** afecta globalmente a Expansion. Deja la casilla desmarcada para conservar la instalación original. Si activas la personalización, el panel guarda los mínimos anteriores de iluminación 0 y 1. Al desmarcar y aplicar se restauran. No se cambia el modo de iluminación. Desde la 1.13 el flanqueo fuera de combate está activo en las patrullas móviles. Se puede cambiar por fila.

## Operaciones de partida

- **Aplicar y arrancar** valida los cambios, solicita confirmación, crea una copia, guarda el perfil e inicia el proceso. Al cancelar, el servidor sigue parado.
- **Nueva partida · borrar y arrancar** exige el servidor parado y escribir BORRAR. Guarda una sola copia previa, aplica los ajustes, verifica la copia de storage_1, aparta el mundo y arranca. Si falla la creación del proceso, intenta devolver el almacenamiento original. La configuración aplicada puede quedar activa. Si el proceso llega a iniciarse y falla después, revisa el RPT y usa Restaurar con la copia fechada antes de volver a jugar. Nunca se activa al actualizar el panel.
- **Sniper Patrol** se añade desde Facciones y patrullas. Usa una fila por bando con tantos grupos como tiradores. El panel fija automáticamente equipo, ruta y tamaño. Los tiradores pertenecen por defecto a West, esperan en posición y pueden moverse al detectar amenazas. Con orígenes automáticos pueden coincidir. Con puntos manuales el mapa reparte los puestos en listas separadas por grupo. Comprueba sobre el terreno visibilidad, pendiente y cobertura.
- **Black Ops Claux** se elige en Por jugador. Incluye MP5-K con silenciador, M70 con mira de caza, munición, portaplacas, ropa negra, mochila, GPS, telémetro, brújula, herramientas, comida y medicinas. Se usan pantalones cargo, botas de combate y mochila de asalto negros. El cuchillo se guarda en los bolsillos del chaleco si hay espacio. El telémetro lleva su propia pila. Comprueba el cargador interno de la M70, la recámara y los accesorios al nacer.
- **Diagnóstico** muestra las versiones declaradas en mod.cpp, recuento de PBO y esquemas JSON. Los informes distinguen la memoria del RPT de la RAM observada por el panel. Las señales de lectura de configuración y los posibles errores no certifican que la misión esté lista.

Para conservar las patrullas instaladas usa **Comprobar** y edita únicamente **Por jugador**. El ejemplo Duo.json reemplaza el perfil completo por Equilibrado, con Black Ops Claux para el anfitrión y Alex Lobo Solitario VSD para Invitado 1. Introduce los SteamID64 solo en Producción. Los conjuntos se aplican al nacer, sin necesidad de borrar personajes.

## Colaboración

Descarga el [paquete completo 1.17](entregas/MongeCo-op-1.17-ES.zip) para actualizar el panel desde PRIMERO-LUNA.txt. Para desarrollar clona el repositorio en una carpeta independiente, actualiza main con git pull --ff-only y trabaja en una rama por cambio. Prueba en Desarrollo y abre una solicitud de incorporación. Mantén fuera de Git las instalaciones, las cuentas, los registros, el ZIP de diagnóstico y las copias del mundo. Nunca instales el repositorio completo en DayZServer.

El historial público empieza en 1.8. Los paquetes privados anteriores y la capa opcional de senderismo quedan fuera de GitHub. El panel detecta esa capa si ya existe en Cartografia. No subas ramas privadas ni todas las etiquetas a la vez.

## Equipo por jugador

En Desarrollo pulsa **Por jugador…** y configura hasta cinco plazas. El ejemplo [Lobo Solitario](MongeCo-op/Ejemplos/Lobo-Solitario.json) asigna la VSD al Invitado 1 y deja al resto con Vanilla. Es un perfil completo de Equilibrado. Para conservar vuestros ajustes de partida, cambia solo las plazas desde el panel con la configuración habitual cargada.

En Producción, con el servidor parado, pulsa **Comprobar** antes de editar. En **Por jugador…** elige la plaza de cada uno, escribe su SteamID64 decimal de 17 cifras y selecciona su equipo. Las plazas son etiquetas fijas, independientes del orden de entrada. Las cuentas se asignan manualmente. Elige **Aceptar asignaciones** y **3 Aplicar**. Revisa las diferencias, acepta la copia y arranca. Las vidas existentes conservan el inventario. No hace falta borrar la partida.

Cada plaza admite Vanilla, conjuntos predefinidos y un diseño personalizado. Al elegir **Usar equipo común** hereda el conjunto general. Al volver todas las plazas al equipo común, desactivar Atajos e inicio conjunto y elegir Sin patrullas se recupera el init.c anterior y la vía nativa de DayZ. Importar otro perfil reemplaza todas las asignaciones de equipo, pero conserva las cuentas locales. El JSON exportado no incluye identificadores. No compartas la misión generada, identidades.json ni las copias.

## Informes y partidas nuevas

En Producción, inicia el servidor desde el panel y déjalo abierto hasta que termine el proceso. Cada arranque genera un informe, aunque los jugadores salgan y vuelvan a entrar varias veces. Pulsa **Informes** y elige una fecha. Los TXT se guardan en DayZServer/MongeCo-op-Informes, fuera de las copias del mundo. Si cierras el panel antes de tiempo, vuelve a Producción con el servidor parado y las mismas rutas. El informe recuperado será parcial. Evita arrancar por otros medios entre ambas acciones porque podrían mezclarse registros.

**Parar / reiniciar · conservar partida** guía el cierre normal. Para empezar de cero, espera a que termine el proceso, vuelve al panel y usa el botón rojo **Nueva partida · borrar y arrancar…**. Comprueba la ruta y escribe BORRAR. El panel hace una copia completa, compara nombres y tamaños de los archivos de storage_1 y mueve el original a la carpeta de esa copia. Tras confirmar la aplicación, el panel intenta arrancar una sola vez. Se retiran los personajes y el mundo persistente de la instancia 1. Se mantienen los mods, los ajustes, los informes y los datos externos a storage_1. Para deshacerlo, para el servidor y usa Restaurar con la carpeta fechada. Se recuperarán también la configuración y las contraseñas de esa fecha. Las copias son privadas y ocupan espacio. Comprueba el disco antes de encadenar ensayos.

## Mapa opcional

En ambos modos pulsa Mapa para editar orígenes por fila. Consulta [cartografía y atribución](MongeCo-op/Cartografia/LICENCIA.txt). Respeta la licencia ADPL-SA de los recursos de Bohemia Interactive.

## Entregas

Cada versión, incluidas las candidatas y las correcciones, debe incluir un ZIP completo listo para extraer en `entregas/MongeCo-op-<versión>-ES.zip`. Guarda el ZIP en Git junto con la documentación de la entrega. Conserva los paquetes públicos anteriores y asigna una versión nueva si cambia su contenido.

**Paquete actual** · [MongeCo-op 1.17 ES](entregas/MongeCo-op-1.17-ES.zip)

Se verificó el CRC de los 47 archivos y su coincidencia exacta con Git. Desde una extracción limpia pasaron 60 pruebas sin ventanas y, al activar la interfaz, las 72 pruebas (65 de regresión y 7 de aislamiento). Se usaron Python 3.12 y Central Economy 7d5a029 con Chernarus y Livonia. En Linux el lanzador de aislamiento define `os.startfile` para que la prueba pueda bloquearlo. Quedan pendientes la compilación de Enforce y la comprobación en el servidor real. SHA-256 del ZIP `8ed4ee4b98fe6b567e548c01e5f004a7ec37e197b1977eae22880f4fc0181daf`.

### Preparar una entrega

1. Actualiza el número de versión, la guía y los cambios. Revisa con `git ls-files MongeCo-op/` que estén todos los archivos necesarios, incluidos los módulos y recursos nuevos. Excluye contraseñas, rutas locales, datos de partida, registros, copias, cachés y archivos personales.
2. Guarda en un commit los archivos de la versión. Desde la raíz del repositorio ejecuta el siguiente ejemplo de PowerShell con la versión que corresponda.

```powershell
$version = '1.17.1'
$zip = "entregas/MongeCo-op-$version-ES.zip"
if (Test-Path -LiteralPath $zip) { throw 'Esta entrega ya existe. Usa una versión nueva.' }
git archive --format=zip --output=$zip HEAD -- MongeCo-op/
if ($LASTEXITCODE -ne 0) { throw 'Ha fallado la exportación.' }
python -m zipfile -t $zip
python -m zipfile -l $zip
```

3. Comprueba la integridad y el contenido. El ZIP debe contener una única carpeta raíz `MongeCo-op/` con el panel, todos sus módulos, la guía, el prompt, la auditoría y cualquier otro recurso necesario. Extrae en una carpeta vacía y verifica el paquete sin depender de archivos de versiones anteriores.
4. Actualiza el enlace al paquete actual, añade el ZIP y el README a Git y comprueba que ambos figuren en el commit de entrega. Documenta las pruebas realizadas y las pendientes.
