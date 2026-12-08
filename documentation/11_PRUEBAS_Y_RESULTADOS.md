# 11 · Pruebas y resultados

| Prueba | Resultado |
|---|---|
| Copia preservada y entrada | SHA-256 idéntico, copia marcada solo lectura. |
| Identidad y firma del instalador | PE32 x86, Inno 6.7.0, Authenticode ausente según Windows y directorio PE sin tabla de certificados. |
| Listado, integridad y extracción Inno | Los tres comandos terminaron correctamente. `--test` llegó a `Done.`. |
| Comparación de carga útil e instalación | 5.564 de 5.564 archivos de aplicación coinciden. Los dos archivos de desinstalación y cuatro extras Python se inventariaron aparte. |
| Recuperación Qt | 95 recursos RCC y 71 unidades QV4. Se comprobó el SHA-256 de cada archivo recuperado y el cotejo byte a byte de las unidades QV4 contra el PE. |
| REA MCP | Apertura del PE e inspecciones de certificados e importaciones realizadas. El intento profundo sobre Desktop agotó 330 s. |
| REA y Ghidra con el sidecar | Análisis de 477 funciones reconocidas y 195 cadenas según el [inventario del proveedor](../laboratory/rea/sidecar-overview.json). El análisis de la función de entrada vía [MCP](../laboratory/rea/sidecar-mcp-summary.json) y [CLI](../laboratory/rea/sidecar-function.json) produjo el mismo identificador principal de evidencia. |
| Ghidra directo | Importación y análisis del sidecar, pseudocódigo y llamadas de su entrada. Importación del ejecutable principal y exportación dirigida de su función RCC. |
| Procedencia de scrcpy | El servidor JAR coincide por tamaño y SHA-256 con el artefacto oficial de scrcpy 4.1. La revisión registrada en el JAR también coincide con un commit oficial. [Evidencia](../laboratory/static-analysis/scrcpy-upstream.json) |
| Activación, modo offline, dispositivos y rendimiento | Pendientes de una concesión válida, un entorno de ejecución autorizado y dispositivos propios. |
| Shannon | Evaluación documental completada. No se ejecutó un escaneo. |

## Reproducción local

Los comandos siguientes se ejecutaron en el laboratorio original con el instalador proporcionado por su propietario. En una copia de este repositorio público, las rutas del instalador, de las herramientas y de la extracción requieren esos mismos insumos. [Alcance de la publicación](../PUBLICACION.md)

En PowerShell, desde la raíz del laboratorio:

```powershell
$package = '.\original\CorpMobiCore-Setup-1.0.2-x64.exe'
Get-FileHash -LiteralPath $package -Algorithm SHA256
Get-AuthenticodeSignature -LiteralPath $package
$extractor = (Get-ChildItem -LiteralPath '.\dependencies\tools\innoextract-win-670' -Recurse -Filter innoextract.exe | Select-Object -First 1).FullName
& $extractor --list $package
& $extractor --test $package
& $extractor --extract --output-dir '.\laboratory\extracted' $package
python .\scripts\inventory.py .
python .\scripts\recover_qt_resources.py .\laboratory\extracted\app\MobiCoreDesktop.exe .\recovered-source\resources\desktop .\laboratory\static-analysis\rcc-desktop.json
python .\scripts\recover_qv4.py .\laboratory\extracted\app\MobiCoreDesktop.exe .\recovered-source\compiled\desktop .\laboratory\static-analysis\qv4-desktop.json
```

El laboratorio incluye el [informe de tiempos del proveedor](../laboratory/rea/desktop-ghidra-timeout.json), el [registro Ghidra del sidecar](../laboratory/ghidra/sidecar-headless.log), el [pseudocódigo de la entrada](../laboratory/ghidra/sidecar-entry.c), su [grafo de llamadas directo](../laboratory/ghidra/sidecar-entry.txt) y el [pseudocódigo del registro RCC](../laboratory/ghidra/desktop-rcc.c).

La validación final comprobó los enlaces locales de los 11 informes, la integridad ZIP de los dos JAR, las seis referencias nativas de licencia y la lectura de la [captura de recursos](../laboratory/static-analysis/captura-recursos.png).
