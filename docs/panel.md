# Panel, misión y diagnóstico

## Límites de escritura

- [Panel.pyw](../MongeCo-op/Panel.pyw) abre en Desarrollo. [simulador.py](../MongeCo-op/simulador.py) comparte generadores con Producción y usa plantillas de ejemplo. Un ensayo guarda opciones. Una copia de Producción incluye estado privado. **Comprobar** recarga lo guardado, así que debe preceder a la edición.
- [motor.py](../MongeCo-op/motor.py) prepara una misión propia desde la oficial y pasa la ruta absoluta nativa a `-config` para evitar fallos de resolución. El diagnóstico lee metadatos, PBO y esquemas. No demuestra integridad ni compatibilidad binaria. Las claves compartidas quedan fuera de las copias y pueden quedar instaladas si falla la preparación.
- Aplicar valida, copia e intenta revertir escrituras fallidas. Restaurar prepara ambas carpetas antes del intercambio. La marca de copia completa y la comparación de nombres y tamaños de `storage_1` al apartarlo no prueban coherencia interna. Evitar dos paneles simultáneos y prever espacio para dos copias. Si el proceso arranca y luego falla, comprobar estado antes de restaurar. Véase [Luna](../MongeCo-op/PRIMERO-LUNA.txt).
- [mapas.py](../MongeCo-op/mapas.py) separa misión, perfil de servidor, límites, calendario, copias e informes. Los perfiles portables pertenecen a un mapa. En Livonia se excluyeron con margen ocho áreas de gas de la referencia [Central Economy](https://github.com/BohemiaInteractive/DayZ-Central-Economy/tree/7d5a029/dayzOffline.enoch). Nombres como Swarog son orientativos. Revisar áreas al cambiar de misión.
- [opciones.py](../MongeCo-op/opciones.py) y el motor conservan `diurno` para perfiles antiguos. `horaInicio` admite 0–23 (9 si falta). La hora fija reinicia también la fecha del mapa. Desactivarla pide SystemTime persistente. Activar el XML meteorológico afecta al archivo completo.

## Nacimiento y equipo

[Reglas nativas](https://community.bistudio.com/wiki/DayZ%3APlayer_Spawning_Configuration) rotan grupos de aparición por tiempo. Para un inicio conjunto, [inicio.py](../MongeCo-op/inicio.py) e [inicio.c](../MongeCo-op/inicio.c) conservan el XML original y eligen posición antes de CreatePlayer. La marca MongeInicio110.txt abre el sorteo al estrenar mundo. MongeOrigen112.json guarda el primer puesto y los miembros para que el regreso sobreviva al reinicio. Recuperar en una partida antigua fija un origen nuevo. Ambos archivos son locales.

Hasta 32 intentos por plaza, con margen para el resto, agua, pendiente, zonas peligrosas, malla y obstáculos. Si falla el primero se cancela el grupo. Después solo vuelve al punto nativo la plaza afectada. La geometría cargada antes del nacimiento puede ser incompleta.

El [preset nativo](https://community.bistudio.com/wiki/DayZ%3ASpawning_Gear_Configuration) sustituye StartingEquipSetup. Por eso [jugadores.py](../MongeCo-op/jugadores.py) y [equipo.py](../MongeCo-op/equipo.py) desactivan el preset global al personalizar plazas y seleccionan por identidad en la misión privada. Recomponer desde el original y verificar la huella evita pisar cambios ajenos. Nunca exportar identidades ni la misión generada. Para recuperar el init.c base retirar también inicio especial, atajos y patrullas.

[atajos.c](../MongeCo-op/atajos.c) actúa tras la implementación base de [OnClientNewEvent](https://github.com/BohemiaInteractive/DayZ-Script-Diff/blob/806f108/scripts/5_mission/mission/missionserver.c), limitado por los huecos reales. La reconexión conserva el inventario. `types.xml` permite contrastar clases, pero el montaje y la capacidad se validan jugando. La [cantimplora](https://github.com/BohemiaInteractive/DayZ-Script-Diff/blob/806f108/scripts/4_world/entities/itembase/edible_base/bottle_base/canteen.c) puede adquirir agentes al crearse. Se intenta al final, se llena, limpia y descarta si falla la comprobación.

## Interpretar una sesión

[seguimiento.py](../MongeCo-op/seguimiento.py) e [informes.py](../MongeCo-op/informes.py) siguen el proceso iniciado por el panel. Una sesión puede abarcar varias conexiones. Contrastar solo bytes nuevos y una fuente por tipo de evento. Rotación, truncado, cambios de reloj o recuperación tras cerrar el panel pueden dejar huecos. La cronología local admite medianoche en sesiones observadas de menos de 24 horas.

- Los FPS medios son la media simple de muestras del RPT, con arranque y cierre. El umbral orientativo de 35 procede de [Expansion](https://github.com/salutesh/DayZ-Expansion-Scripts/wiki/AI-Performance-Tuning) con límite de 60. El panel no impone ese límite. La RAM residente del proceso y la memoria del RPT son medidas distintas.
- Los picos son máximos publicados. No sumarlos como individuos. Diferenciar retirada con efectivos, sin ellos, sin cantidad y eliminación. La última línea disponible no acredita quién causó una baja ni cuántas IA siguen vivas. Para interpretar techo, rutas y extras consulta [patrullas](patrullas.md).
