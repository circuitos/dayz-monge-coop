# Ensayos del laboratorio y hoja de ruta

Propuesta vinculada al [diseño](laboratorio.md). Todos los umbrales son **objetivos iniciales**, pendientes de calibrar con la referencia. No hay resultados de juego del complemento.

## Primer experimento

Una IA, una casa de dos plantas, un cargador compatible marcado arriba y una posición de control justo debajo. Mismo acceso, arma, huecos, luz y observador apartado. Desactivar recarga ilimitada global e individual y confirmar reservas reales. Sin combate en la primera serie.

1. A deja actuar a Expansion desde la entrada con saqueo habilitado. B solo añade un recorrido de puntos revisados por el administrador. Una tercera serie coloca el cargador al alcance en la planta baja para aislar el inventario de la navegación.
2. Registrar entrada, paso por escalera, llegada al volumen superior, aproximación, transferencia y salida. Finalizar a los 180 s. Si pasa bajo el objeto, debe constar como fallo de planta. Si llega y lo ignora, investigar compatibilidad, necesidad y acceso antes de cambiar rutas.
3. Repetir con puerta bloqueada, cargador incompatible, inventario lleno y aparición de una amenaza. El abandono ante peligro se evalúa aparte. Si A y B ya alcanzan el objetivo, evitar complejidad adicional.

## Cómo comparar

- **Tres referencias**. Expansion sin instrumentar para coste, Expansion instrumentada sin decisiones nuevas para conducta, y la misma con una sola política activada. Usar vídeo o recuento manual en una muestra para auditar el registro. Comparar a igual carga y equipo. Alternar orden AB/BA por pareja y equilibrar orientaciones y puntos de inicio.
- **Manifiesto por ejecución**. Versión de esquema, escenario y variante, ID de ejecución y pareja, compilaciones de DayZ y mods, revisión propia, huella de ajustes, mapa, modelo y transformación del edificio, hora, clima, jugadores, facciones, equipo efectivo y semilla de las decisiones propias. El azar del motor y la navegación pueden variar. Registrar discrepancias antes de empezar.
- **Eventos locales**. Un JSON por línea con secuencia, milisegundos desde inicio, actor, grupo, orden, objetivo u objeto seudónimos, tipo, posición, resultado, motivo y origen de la evidencia. Separar petición, aceptación, progreso, interrupción y efecto. Muestras de posición a 2 Hz para el grupo activo y cambios de objetivo, visión, cobertura, disparo, daño e inventario por evento si se verifican. Si solo hay diferencias de inventario, indicar su menor certeza. Sin cuentas, chat, rutas personales ni credenciales.
- **Cierre**. Resumen por escenario y variante con éxitos/intentos, abandonos por causa, datos perdidos, mediana, percentil 95, coste y enlace local a la traza. Registrar los plazos agotados como fallos, nunca descartarlos del denominador. Separar fallos de instrumentación y repetir el par afectado conservando el original. Si falta el cierre, marcar parcial. Rotar a 10 MiB por archivo y conservar localmente las últimas 20 ejecuciones completas salvo series fijadas.
- **Decisión**. Ensayo exploratorio de 10 parejas por condición y, para promover cambios, al menos 30 parejas nuevas por condición. Fijar antes una métrica principal. Informar diferencia absoluta y un intervalo del 95 % por remuestreo de parejas completas, no de disparos individuales. Si incluye ausencia de mejora, resultado inconcluso. Ampliar la muestra antes de promover. Publicar también regresiones por modelo, distancia y facción.

## Qué cuenta como éxito

| Pregunta | Medición y control |
| --- | --- |
| ¿Saqueó algo útil? | Objetos compatibles adquiridos / oportunidades accesibles preparadas, por suelo, infectado, IA y humano de prueba por separado. Confirmar ID de origen, salida del contenedor y llegada a la IA. Si se apilan cartuchos, conciliar cantidades o marcar incierto. Separar objetos caídos al suelo. Verificar uso o recarga posterior. |
| ¿Registró la casa? | Volúmenes interiores anotados en coordenadas locales transformadas al mundo. Exigir dos muestras consecutivas dentro de la planta y visión de un punto de inspección de la sala. Informar salas únicas / accesibles, repeticiones, tiempo y salida. Bloqueo si en 15 s de orden de marcha no progresa 1 m por la ruta y no está en combate. |
| ¿Sirve la altura? | Contar llegada segura, línea libre desde el arma al sector previsto, exposición desde la amenaza y ruta de retirada. Probar ventana cerrada, parapeto, escalera y tejado inaccesible. Descartar alturas sin retorno. |
| ¿Cooperan? | Ante contacto conocido, medir tiempo expuesto, cobertura que realmente bloquea la línea enemiga y segundos con un miembro cubriendo mientras otro avanza. Flanqueo útil si hay ángulo de al menos 45° desde el blanco entre dos miembros con visión durante 2 s. Registrar bajas amigas y cruces de tiro. |
| ¿Administran munición? | Disparos confirmados por amenaza neutralizada, reservas finales, tiempo sin munición, cambios de blanco y supervivencia. Contar también ensayos sin baja y consumo por minuto de contacto. Si solo se dispone de consumo, conciliar cargas, recámara, descartes y adquisiciones. No equiparar solicitudes de disparo a proyectiles. |
| ¿Resulta creíble el tiro? | Distancias de 25, 55, 65, 150 y 300 m, alternando blanco quieto y móvil. Medir demora desde primera visión hasta primer tiro e impacto, disparos con impacto / disparos confirmados y ráfaga. Separar arma, mira, postura, luz y protección. Un perdigón o varios eventos de daño no equivalen a disparos independientes. |

## Fases y puertas de aceptación

| Fase | Entregable y criterio para avanzar |
| --- | --- |
| 0 · Compatibilidad | Revisar permisos y probar menú nativo, altas, estado y bajas en dedicado. Dos arranques limpios y reconexión de ambos clientes. Tras aprobación del diseño, validar las API con la versión instalada. Si falta una señal, documentar alternativa y precisión antes de usarla como métrica. |
| 1 · MVP del laboratorio | 20 ciclos consecutivos crear → ordenar → observar → limpiar, incluyendo cancelación al crear, muerte del líder y desconexión. Cero residuos propios tras 10 s, cero cambios en grupo ajeno y 20/20 solicitudes sin permiso rechazadas y ningún efecto duplicado al repetir una orden. Probar cada orden al menos dos veces con resultado o motivo de fallo. Detectar 10/10 controles de planta incorrecta y 10/10 transferencias conocidas. |
| 2 · Entrada y búsqueda | Dos modelos de casa y dos orientaciones por modelo. Grafo manual de puertas, escaleras, salas y salidas. Un reintento por tramo, después abandonar. Alcanzar la planta prevista en ≥80 % de recorridos libres, mejorar cobertura de salas ≥20 puntos porcentuales frente a A y limitar bloqueos al 10 %. |
| 3 · Saqueo por necesidad | Priorizar reservas compatibles, curación y mejoras visibles según huecos y riesgo. Mejorar adquisiciones útiles ≥15 puntos por origen viable, sin duplicados ni transferencias a distancia. Mantener el saqueo humano fuera de campaña si la API no lo permite. |
| 4 · Ventanas y equipos | Puntuar puestos por sector, cobertura y escape. Reservar posiciones distintas, alternar observador y móvil, esperar con plazo y retirarse al perder contacto. ≥80 % de puestos alcanzados con tiro válido, cero caídas y reducción ≥15 % del tiempo expuesto sin aumentar bajas amigas. |
| 5 · Fuego y blancos | Comparar primero configuración nativa. Después ensayar reserva mínima, prioridad por peligro observado y retirada frente a infectados evitables. Reducir ≥15 % el consumo por minuto de contacto sin perder más de 5 puntos de supervivencia ni empeorar más del 10 % el tiempo mediano al primer impacto. Informar blancos nunca alcanzados por separado. |
| 6 · Campaña y panel | Comparar tres rutas de 45 minutos con el dúo junto y separado, primero en copia aislada de Chernarus y luego en Livonia. Exigir importación del 100 % de informes completos de prueba, rechazo de parciales como resultados válidos, dos reinicios sin pérdidas y vuelta al perfil original. Validar de nuevo tras actualizaciones de Workshop. |

## Presupuesto transversal

Escalonar consultas por grupo, guardar puntos por modelo y limitar rayos y búsquedas al entorno inmediato. Empezar con cuatro agentes, luego 10, 20 y 40 en pruebas específicas de carga. Medir unidades vivas reales. Si se supera el presupuesto, reducir observación visual y aplazar planificación. No perder silenciosamente eventos de cierre.

Para cada escalón, tres tandas de 15 minutos tras calentamiento. Registrar FPS de servidor y clientes, RAM, duración del trabajo propio por ciclo, tamaño de registro y eventos omitidos. Objetivo de coste adicional ≤5 % de FPS medianos frente a la misma escena sin complemento, percentil 95 de trabajo propio ≤2 ms por ciclo si el reloj lo permite y cero pérdidas de eventos críticos. Si el RPT ofrece pocas muestras, prolongar y declarar resolución. No atribuir una diferencia a la IA solo por la media del informe.

**Criterio de juego**. Alternar recorridos sin revelar la variante al observador. Registrar por separado disparos lejanos, indicios de presencia, contactos evitados, sorpresas con explicación perceptiva y minutos de calma. Puntuar tensión y justicia de 1 a 5 antes de mirar trazas. Con dos jugadores es una señal cualitativa. Rechazar ventajas basadas en conocer la posición real de un humano oculto. Una patrulla que decide dejar pasar al dúo puede ser un buen resultado.
