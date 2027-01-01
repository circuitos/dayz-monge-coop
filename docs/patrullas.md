# Patrullas de MongeCo-op

## Del perfil a la misión

[perfiles.py](../MongeCo-op/perfiles.py) genera categorías y patrullas desde la plantilla conservada. Aplicar sustituye la lista completa, incluidos puestos o eventos ajenos a la selección. Los orígenes errantes se reparten para evitar superponer facciones sistemáticamente. Las coordenadas relativas de edificios militares pertenecen al objeto. [mapa.py](../MongeCo-op/mapa.py) representa el borrador en X/Z. Un punto manual con Y cero deja al motor resolver el suelo. Comprobar pendiente, obstáculos y coincidencias con eventos.

[conducta.py](../MongeCo-op/conducta.py) distingue rol, facción y ajustes globales. La plantilla de patrullas requiere v32. La visión nocturna opcional requiere AISettings v20. Solo se gestionan los mínimos de LightingConfigMinNightVisibilityMeters. Se conserva el original en vision-original.json y se bloquean escrituras ante cambios externos. Mantener Admins local. Tras actualizar Workshop contrastar con una plantilla limpia, sin alterar m_Version para forzar compatibilidad.

Los tiradores comparten Scout. Si falta, se busca el conjunto WEAPON compatible en WestLoadout. El puesto HALT, la óptica y el umbral de distancia no garantizan postura ni inmovilidad. [interior.py](../MongeCo-op/interior.py) reparte Amenaza latente entre West, Mercenaries y Raiders para reducir guerras entre supervivientes sin suprimirlas. Las alternativas del [equipo intermedio](https://github.com/salutesh/DayZ-Expansion-Scripts/blob/bd99afc/DayZExpansion/Core/Scripts/4_World/DayZExpansion_Core/Classes/Prefab/ExpansionPrefabObject.c#L336-L360) comparten nombre para sortear una. Se protege cualquier MongeInteriorLoadout.json local diferente.

## Por qué puede quedar vacío el NWAF

Consultar el [ciclo de Expansion](expansion.md). Quedarse cerca de las bajas puede bloquear el origen aunque pase el tiempo de reaparición. [botin.c](../MongeCo-op/botin.c) separa cada cinco segundos las bajas de grupos propios ya sin vivos. Conserva cuerpos para saqueo y procura retirarlos a los 20 minutos o por exceso sobre 40, respetando jugadores a menos de 100 m. Liberar el origen deja pendientes los temporizadores y cupos de Expansion.

- El prefijo `Monge113_` delimita los grupos gestionados. Tras excepciones al recorrer GetAll, se toma la lista, se validan referencias e índices y se vuelven a resolver grupos por ID. Evitar retener punteros a grupos. Sigue sin atribuirse el fallo de memoria observado al cerrar.
- Se procesan hasta cuatro IA nuevas por segundo. El contador de casillas podía dar cero incluso tras crear objetos, por lo que se retiró el relleno repetitivo. Ahora se limitan suministros y se intenta una reserva compatible o munición suelta. Los extras creados pueden consumirse. Para medir saqueo natural hay que excluirlos.
- MongeIman limita el desvío a una patrulla ociosa, con oportunidad cada 120 s y caducidad de diez minutos fuera de combate. Prioriza un edificio accesible cerca del destino. Amenaza latente lo desactiva de partida. MongeTactica muestrea cada 30 s. Un porche puede contar como techo. Ni el destino ni la muestra acreditan entrada.

## Referencias geométricas para regresión

Con los perfiles de 1.20, contar orígenes dentro del anillo por fila, limitar por cupo y multiplicar por tamaño máximo. Ambos perfiles permiten 20 patrullas y 40 IA globalmente.

| Jugador fijo X/Z | Perímetro de Guerra, grupos / IA | Amenaza latente, grupos / IA |
| --- | ---: | ---: |
| 4550 / 10300 | 13 / 30 | 4 / 10 |
| 3858 / 9899 | 15 / 32 | 6 / 13 |

Los 40 orígenes de Amenaza latente están separados más de 400 m y contrastados con [eventos de Chernarus](https://github.com/BohemiaInteractive/DayZ-Central-Economy/blob/7d5a029/dayzOffline.chernarusplus/cfgeventspawns.xml). Ninguno se activa desde los 49 puntos costeros de referencia. Para comparar Vivo y Activo en el interior se usó otra métrica, presencia de al menos un anillo civil o bandido en la malla X 2500–12000 y Z 4500–13500 cada 500 m. Con el primer punto de cada lista simulada, Vivo cubrió 48/380 y Activo 318/380. Estas pruebas omiten relieve, sorteo, patrullas previas, movimiento y otros jugadores. Medir encuentros en partida.
