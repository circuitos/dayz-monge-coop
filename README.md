# MongeCo-op

Panel en español para preparar y administrar una partida privada de DayZ con Expansion AI en Chernarus o Livonia. Permite simular ajustes en **Desarrollo** y aplicarlos desde el PC anfitrión en **Producción**.

**[Descargar MongeCo-op 1.20 ES](entregas/MongeCo-op-1.20-ES.zip)** · [Pruebas pendientes](MongeCo-op/AUDITORIA.md) · [Historial y descargas](docs/historial.md)

ZIP verificado desde una extracción limpia. Sus 50 archivos coinciden con el [commit de la entrega](https://github.com/circuitos/dayz-monge-coop/commit/43fcfab) y pasaron la comprobación de CRC. SHA-256 `0c0b7625df4c1b845aa69bfdfc52c959a324aa8d0cb56dbf6a8075831f0224e0`.

## Empezar

| Quiero… | Dónde empezar |
| --- | --- |
| Instalar por primera vez | Extrae el ZIP y abre [LEEME.html](MongeCo-op/LEEME.html) en el navegador. |
| Actualizar conservando la partida | Sigue [PRIMERO-LUNA.txt](MongeCo-op/PRIMERO-LUNA.txt) en la carpeta del panel activo. También puedes usar el [mensaje para Luna](MongeCo-op/Prompt-ChatGPT.txt). |
| Probar ajustes sin servidor | Abre Panel.pyw en Desarrollo. Elige un [perfil](MongeCo-op/Configuraciones/) o importa el [dúo con Amenaza latente](MongeCo-op/Ejemplos/Duo-Amenaza.json) y pulsa **Simular**. |
| Diseñar patrullas | Consulta el [tutorial de IA](MongeCo-op/Guia-IA-rondadora.pdf) y el [ejercicio resuelto](MongeCo-op/Ejemplos/Frontera-Guardias.json). |

Para compartir ajustes, envía solo el JSON exportado. Mantén en privado las cuentas, los registros, el diagnóstico y las copias del mundo.

## Documentación por tarea

Empieza por la fila que corresponda. El historial solo hace falta para rastrear un cambio.

| Tarea | Referencia |
| --- | --- |
| Revisar una instalación o validar una partida | [Protocolo de Luna](MongeCo-op/PRIMERO-LUNA.txt) y [aceptación](MongeCo-op/AUDITORIA.md) |
| Cambiar la misión, equipo, mapas, copias o informes | [Panel y misión](docs/panel.md) |
| Ajustar perfiles, encuentros, relevos, botín o zonas imán | [Patrullas de MongeCo-op](docs/patrullas.md) |
| Verificar qué hace Expansion y qué interfaces ofrece | [Lectura de los scripts](docs/expansion.md) |
| Revisar el complemento de IA propuesto, aún sin implementar | [Arquitectura y MVP](docs/laboratorio.md) · [Experimentos y fases](docs/ensayos.md) |

## Desarrollo y pruebas

Trabaja en un clon separado de la instalación. Usa Python 3.12 y las misiones oficiales de Chernarus y Livonia en carpetas hermanas. Para reproducir las comprobaciones geométricas de 1.20 usa [Central Economy 7d5a029](https://github.com/BohemiaInteractive/DayZ-Central-Economy/tree/7d5a0298ed1382d36e1d95c86f4b88b981961a5f). Desde la raíz del repositorio ejecuta en PowerShell lo siguiente.

```powershell
py -3 -B pruebas_modos.py
py -3 -B pruebas.py "RUTA_DE_MPMISSIONS\dayzOffline.chernarusplus"
```

Para probar también las ventanas, añade `--interfaz` a ambos comandos fuera de una partida. Consulta las [licencias de cartografía](MongeCo-op/Cartografia/LICENCIA.txt) y las [reglas de publicación](AGENTS.md).

## Entregas

1. Asigna una versión nueva a cada entrega, incluidas candidatas y correcciones. Actualiza la versión del panel, la guía, el protocolo y el mensaje de Luna. Sustituye el estado y las pruebas pendientes en [AUDITORIA.md](MongeCo-op/AUDITORIA.md). Mantén las decisiones vigentes en la nota temática correspondiente y resume la versión en el [historial](docs/historial.md). Solo la auditoría viaja en el ZIP junto con las guías de usuario. Revisa `git ls-files MongeCo-op/` y guarda los cambios en un commit.
2. Exporta únicamente la aplicación completa en español desde ese commit. Conserva los ZIP anteriores.

```powershell
$version = Read-Host 'Versión'
$zip = "entregas/MongeCo-op-$version-ES.zip"
if (Test-Path -LiteralPath $zip) { throw 'Usa una versión nueva.' }
git archive --format=zip --output=$zip HEAD -- MongeCo-op/
if ($LASTEXITCODE -ne 0) { throw 'Ha fallado la exportación.' }
python -m zipfile -t $zip
python -m zipfile -l $zip
```

3. Verifica una única raíz `MongeCo-op/`, el contenido contra Git y los CRC. Extrae en una carpeta vacía, prueba esa copia y registra las comprobaciones y lo pendiente.
4. Actualiza la descarga y su SHA-256 en esta página. Guarda el ZIP y el README en Git y comprueba el commit publicado.
