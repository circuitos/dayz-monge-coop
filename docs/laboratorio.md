# Complemento de IA · propuesta para revisión

**Decisión propuesta** · Construir primero un laboratorio privado en Chernarus con una interfaz mínima dentro del juego y diagnóstico en el servidor. Mantener el combate, la percepción y el desplazamiento de Expansion como referencia. Activar después una sola decisión nueva por ensayo. Este documento no habilita ninguna función del panel.

El objetivo es que un encuentro pueda terminar con un superviviente que escucha, espera, saquea o se retira sin disparar. Medir solo bajas premiaría enemigos omniscientes. La [evidencia técnica](expansion.md) y el [plan de evaluación](ensayos.md) separan lo que existe de las hipótesis.

## Viabilidad y límites

| Alcance | Confianza antes del prototipo | Prueba decisiva |
| --- | --- | --- |
| Generar grupos, cambiar equipo, dar destinos y observar objetivos | Alta para los mecanismos individuales | Repetir el ciclo completo en dedicado sin modificar otras patrullas. |
| Confirmar saqueo de suelo, infectado o IA | Media | Seguir un objeto único hasta manos, carga o accesorio. Medir también las oportunidades ignoradas. |
| Saqueo de humanos | Baja para nuestras patrullas no persistentes | Ensayo separado con personaje de prueba autorizado. Evitar activar persistencia solo para obtener armas. |
| Casas y posiciones de tiro | Media con puntos revisados por modelo | Alcanzar una segunda planta sobre el mismo X/Z y salir por ruta válida. Sin garantía para edificios arbitrarios. |
| Imponer blanco, disciplina o flanqueo durante combate | Baja para control directo estable | Verificar si basta con influir en posición, equipo y oportunidad. Si exige reemplazar estados internos, limitar el alcance y solicitar una extensión al proyecto. |

## Distribución y permisos

- La [licencia incluida](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/Scripts/Data/Licence.html) restringe modificación, redistribución e ingeniería inversa. [Hay archivos BY-NC-ND 4.0](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/3_Game/DayZExpansion_AI/Settings/Patrols/ExpansionAIPatrolBase.c#L1-L11) y [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2792982069) restringe republicar el artículo. Escribir código propio y declarar dependencias externas. Excluir fuentes, PBO, recursos y claves de terceros de nuestra distribución. La existencia de callbacks para terceros es una señal técnica, no una autorización general. Antes de usar sobreescrituras dudosas o distribuir, aclarar por escrito con los autores el uso de `modded class`, las condiciones privadas y la publicación. Sin aclaración, limitarse a composición y observación externa o detener la capacidad afectada.
- **Opción recomendada para el laboratorio**. Un mod propio firmado en servidor y ambos clientes de prueba mediante `-mod`, después de CF, Dabs Framework, Expansion Core y Expansion AI. Declarar la dependencia [DayZExpansion_AI_Scripts](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afcf566ccef2cc3cf78682ae21ee04eac72a/DayZExpansion/AI/Scripts/config.cpp#L1-L16) y comprobar orden real y versiones. Usar DayZ Tools para PBO y firma, distribuir .bisign y colocar la .bikey pública propia en el servidor. Guardar la clave privada fuera de Git y del ZIP. Mantener verifySignatures=2 y probar cliente correcto, ausente y desfasado. Negociar versión del protocolo y bloquear órdenes incompatibles. [Empaquetado de Bohemia](https://community.bistudio.com/wiki/DayZ%3AModding_Basics).
- **Variante para la campaña**. Probar más adelante un núcleo sin interfaz mediante [`-serverMod`](https://community.bistudio.com/wiki/DayZ%3AServer_Configuration), sin clases replicadas nuevas, teclas propias ni RPC al cliente. Los clientes seguirían necesitando las dependencias actuales. Exigir conexión, reconexión y combate sin desincronización en dedicado. Si falla, mantener instalación compartida. No confiar en nombres del chat para identificar al administrador.

## Arquitectura mínima

| Pieza propuesta | Responsabilidad y frontera |
| --- | --- |
| Cliente, 5_Mission | Tecla configurable abre una ventana con escenario, grupo, orden, estado y botones de reinicio y limpieza. Envía intención y punto sugerido. Solo dibuja diagnósticos autorizados. |
| Control de servidor, 5_Mission | Recibe [RPC con PlayerIdentity](https://github.com/BohemiaInteractive/DayZ-Script-Diff/blob/806f108/scripts/3_game/dayzgame.c#L3142-L3153), verifica IsAdmin(sender), lista local del laboratorio, instancia habilitada y propietario de ejecución. Deniega por defecto. Valida versión, secuencia, límites, radio y tipos permitidos. Nunca recibe código, rutas o identificadores de cuenta como autorización. |
| Escenario y registro, servidor | Una ejecución activa. Identificador único, manifiesto inmutable, temporizadores y entidades propias. Estados preparado → creando → listo → en curso → terminado o cancelado → limpieza → cerrado. Las solicitudes repetidas devuelven el resultado previo. |
| Adaptador Expansion | Aísla las llamadas de [generación, grupo, observación y órdenes](expansion.md). Declarar los contratos compartidos en 3_Game y la lógica de mundo en 4_World. Mantener llamadas al gestor de misión en 5_Mission. Si cambia un contrato, desactivar esa función y registrar el motivo. |
| Decisiones experimentales | Solo después del MVP. Proponen una tarea con prioridad, motivo, plazo y condición de abandono. El servidor concede una sola orden por grupo. Ante combate, muerte del líder o ruta fallida, ceder control y reevaluar con espera. |
| Registro e informes | El servidor registra hechos y decisiones propias. El cliente recibe un resumen de la unidad seleccionada. El panel podrá leer resultados cerrados sin controlar el juego en vivo. |

## Recorrido del administrador en el MVP

1. **Preparar** una instancia desechable separada de la campaña, laboratorio desactivado por defecto. Elegir un escenario y variante. Congelar ajustes acordados, anotar clima y hora reales, excluir patrullas ambientales, imanes y suministros adicionales. Mantener un grupo de control ajeno solo en pruebas de aislamiento.
2. **Generar** entre una y cuatro IA en total, en uno o dos grupos. Elegir delante del administrador, punto de mira validado o ancla del escenario. Validar en servidor suelo, colisión, distancia a jugadores, zona permitida y separación de todos los miembros. Rechazar posiciones inseguras. Elegir facción, conjunto local, dificultad traducida a límites de precisión y postura de espera o ruta. Mostrar equipo realmente montado.
3. **Crear mediante el adaptador**. Probar primero SpawnAIEx, grupo explícito, facción y formación. Verificar que no queda afiliación anterior. Evitar mezclar esta vía con patrullas dinámicas en un ensayo. Si se usa CreateEx en otra prueba, respetar cupos, esperar seguidores y verificar retirada sin reaparición. El laboratorio mantiene su propio límite incluso si genera unidades fuera del gestor. Usar nombres fuera de Monge113_ y resolver cada ID contra el registro de la ejecución.
4. **Ordenar** esperar, recorrer puntos, ir a una planta, inspeccionar una secuencia de habitaciones o buscar altura entre dos puestos validados del escenario. En el MVP son recorridos anotados a mano. Para «disparar a objetivo» presentar una IA hostil marcada en una línea de tiro despejada y medir adquisición, decisión y fuego. Clasificar rechazo, pérdida de visión o blanco distinto. No forzar daño ni apuntar al administrador. Diferenciar ensayos dirigidos de decisiones autónomas.
5. **Observar** unidad, líder, destino solicitado y efectivo, posición XYZ, planta, objetivo, línea de visión, amenaza, cobertura, estado disponible, munición, última transición y motivo de la orden propia. Etiquetar lo inferido. Ofrecer pausa de nuevas órdenes sin congelar el mundo.
6. **Cancelar, limpiar o repetir**. Invalidar temporizadores y órdenes antiguas antes de retirar unidades, grupos, cuerpos y objetos rastreados. Verificar pertenencia, excluir humanos y sus inventarios, nunca usar limpieza global. Aplicar también al desconectar el administrador o expirar el plazo. Si queda un objeto transferido, un alta tardía o una ejecución interrumpida por caída, marcar contaminación, bloquear repetición y recuperar la instancia desechable desde su base limpia. Reiniciar crea otro ID con el mismo manifiesto.

## Conducta autónoma después del laboratorio

Separar lo que sabe el evaluador de lo que sabe la IA. El evaluador conoce el objeto sembrado y el blanco de control. El planificador solo recibe percepciones confirmadas, memoria con caducidad y geometría revisada. Probar primero en modo de observación, registrando qué habría propuesto sin enviar órdenes.

- **Necesidad y riesgo**. Con poca reserva compatible, valorar la última fuente observada, coste de ruta, exposición y huecos. Si no hay indicios, buscar en una casa cercana sin conocer su inventario. Recordar intentos fallidos para evitar bucles. Un cuerpo expuesto puede servir de señuelo y quedar intacto.
- **Interiores**. Transformar puntos locales según orientación y posición del edificio. Comprobar malla, paso entre nodos y altura real. Marcar una sala al inspeccionarla y una planta al completar sus salas accesibles. Alternar registro y vigilancia de la salida. Omitir modelos desconocidos y volver al comportamiento nativo.
- **Emboscada y coordinación**. Ante ruido, asignar un sector probable con incertidumbre creciente. Si hay cobertura y salida, un miembro espera fuera de la silueta de la ventana y otro intenta un arco lateral. Reservar el puesto durante un plazo y perder la pista si no hay confirmación. Si se desconoce el origen exacto del ruido, no orientar el grupo hacia coordenadas privadas del jugador.
- **Disciplina**. Comparar perfiles que evitan abrir fuego lejano con poca munición, priorizan amenazas inmediatas y cambian de posición tras revelar el puesto. Mantener el blanco mientras siga siendo peligroso para evitar cambios continuos. Probar primero distancias y equipos con la puntería nativa. Si no hay una vía fiable para inhibir fuego, ensayar estas reglas antes del contacto mediante rutas y retirada. No sustituir la máquina de combate.

## Integración gradual con MongeCo-op

El [motor actual](../MongeCo-op/motor.py) prepara cuatro mods y construye `-mod`. Mantener esa ruta intacta para uso normal. El primer laboratorio arranca en una instalación de ensayo independiente. En la fase de integración, Desarrollo validaría escenarios sin Steam. Producción ofrecería una opción separada para comprobar PBO, versiones, firmas, rutas de prueba y configuración antes de arrancar. Nunca reescribir Admins, init.c o el JSON portable para habilitar el laboratorio.

[informes.py](../MongeCo-op/informes.py) podría asociar la ejecución por ID y ventana de sesión, importar únicamente esquemas reconocidos y comparar dos informes locales. Conservar lectura de sesiones antiguas. Desinstalar retirando la opción de carga y la clave propia si ya no se usa, con servidor parado y copia previa. Comprobar el arranque habitual sin el complemento.
