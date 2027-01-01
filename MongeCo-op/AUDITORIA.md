# Aceptación de MongeCo-op 1.20

**Estado** · En la entrega pasaron 77 pruebas con Python 3.12 y las misiones oficiales de Chernarus y Livonia, incluidas 13 de interfaz en Linux. Cubrieron las 24 horas, perfiles, simulación y aplicación temporal. Quedan por validar la compilación de Enforce, el inventario real, la navegación, los encuentros y el rendimiento en DayZ.

## Qué probar

Usa [PRIMERO-LUNA.txt](PRIMERO-LUNA.txt) para los pasos de instalación, copia, aplicación y vuelta atrás. La sección A rige cualquier actualización. Para esta versión sigue el apartado final **1.20**. Los apartados por versión describen el ensayo de aquel momento. Si cambió un perfil, prevalecen los valores del panel actual. Actualizar no requiere aplicar ni iniciar una partida.

| Ensayo autorizado | Evidencia para aceptarlo |
| --- | --- |
| Arranque y reloj | Dos arranques limpios, misión accesible y ajustes leídos en RPT y script de la misma sesión. Contrasta la hora fija al entrar y la continuidad con reloj persistente. Un proceso activo por sí solo no basta. |
| Partida compartida | Comprueba entrada local, invitado desde otra red y reconexión. Tras cierre normal se conservan posición, inventario y objetos persistentes. Ensaya la restauración de una copia fechada solo en una instancia de prueba. |
| Equipo e inicio (E, H, K, M, Q) | En dos vidas nuevas de prueba invierte el orden de conexión. Contrasta plazas, posición, regreso, miras, pilas, agua limpia, cargadores, recámara, espacio y atajos. Verifica que al reconectar no se duplique nada. El fin de MongeEquipo solo indica que terminó la rutina. |
| Patrullas y percepción (G, L, N, O y 1.20) | Repite la misma ruta con luz, clima y jugadores comparables. Cambia una variable por vez. Registra tiempo hasta contacto y relevo, puestos accesibles, fuego por facción, reservas utilizables y visitas observadas a cada planta. Contrasta FPS de cliente y servidor, RAM, tirones y cierre. |

## Resultado y recuperación

Registra fecha, versiones, mapa, perfil, zona, duración, jugadores, resultado esperado y observado, primera incidencia y decisión. Distingue máximos configurados, muestras de Actividad IA y observaciones directas. Marca los datos ausentes como desconocidos. Conserva informes y copias en privado.

Ante errores de compilación, firmas o pérdida de estado, detén la prueba. Conserva el primer error anonimizado. Con el servidor parado sigue B–E de Luna según el cambio. Para retirar los equipos individuales usa el equipo común en todas las plazas. Si hay cambios externos en `init.c`, revisa la copia antes de sobrescribir. Restaurar el mundo también puede revertir configuración y contraseñas. Las versiones de Steam, claves compartidas y reglas de red quedan fuera de la restauración.
