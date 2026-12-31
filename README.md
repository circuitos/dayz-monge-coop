# MongeCo-op

Panel en español para preparar y administrar una partida privada de DayZ con Expansion AI en Chernarus o Livonia. Permite simular ajustes en **Desarrollo** y aplicarlos desde el PC anfitrión en **Producción**.

**[Descargar MongeCo-op 1.21.1 ES](entregas/MongeCo-op-1.21.1-ES.zip)** · [Cambios y pruebas](MongeCo-op/AUDITORIA.md) · [Versiones anteriores](entregas/)

ZIP verificado por CRC. Sus 53 archivos coinciden con el contenido del repositorio. SHA-256 `6ee1de6df1e708b1e2ae4ec3159470e09e46054fca2c43e45b10b0ac2ece97bd`.

La 1.21.1 corrige el error de validación de la ranura de cinturón (`Hips`). Claux Survival Hunter incluye dos latas de beicon y una cantimplora llena para las nuevas vidas.

## Empezar

| Quiero… | Dónde empezar |
| --- | --- |
| Instalar por primera vez | Extrae el ZIP y abre [LEEME.html](MongeCo-op/LEEME.html) en el navegador. |
| Actualizar conservando la partida | Sigue [PRIMERO-LUNA.txt](MongeCo-op/PRIMERO-LUNA.txt) en la carpeta del panel activo. También puedes usar el [mensaje para Luna](MongeCo-op/Prompt-ChatGPT.txt). |
| Probar ajustes sin servidor | Abre Panel.pyw en Desarrollo. Elige un [perfil](MongeCo-op/Configuraciones/) o importa el [dúo con Amenaza latente](MongeCo-op/Ejemplos/Duo-Amenaza.json) y pulsa **Simular**. |
| Diseñar patrullas | Consulta el [tutorial de IA](MongeCo-op/Guia-IA-rondadora.pdf) y el [ejercicio resuelto](MongeCo-op/Ejemplos/Frontera-Guardias.json). |

Para compartir ajustes, envía solo el JSON exportado. Mantén en privado las cuentas, los registros, el diagnóstico y las copias del mundo.

## Desarrollo y pruebas

Trabaja en un clon separado de la instalación. Desde la raíz del repositorio, con Python 3.12 y las misiones oficiales de Chernarus y Livonia en carpetas hermanas, ejecuta en PowerShell lo siguiente.

```powershell
py -3 -B pruebas_modos.py
py -3 -B pruebas.py "RUTA_DE_MPMISSIONS\dayzOffline.chernarusplus"
```

Para probar también las ventanas, añade `--interfaz` a ambos comandos fuera de una partida. Consulta las [licencias de cartografía](MongeCo-op/Cartografia/LICENCIA.txt) y las [reglas de publicación](AGENTS.md).

## Entregas

1. Asigna una versión nueva a cada entrega, incluidas candidatas y correcciones. Actualiza la versión del panel, la guía, el protocolo, el mensaje de Luna y la auditoría. Revisa `git ls-files MongeCo-op/` y guarda los cambios en un commit.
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
