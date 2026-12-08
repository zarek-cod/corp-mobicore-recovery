# 04 · C++ del Desktop original

El PE x64 analizado, `MobiCoreDesktop.exe`, tiene SHA-256 `06830236a10b48eb7d560c7817453c57cf465963e708b647be40ceff4a83c4b1`. Ghidra conservó 23 823 registros de función, con 22 221 rangos de unwind válidos en el PE. Los rangos y las funciones pueden representar límites diferentes. El catálogo completo reside en `laboratory/phase3/native/desktop.json` del laboratorio local.

| Categoría de evidencia | Desktop | Bridge |
|---|---:|---:|
| Despacho generado por Qt moc | 13 | 0 |
| Entrada de vftable respaldada por RTTI | 793 | 3 |
| Nombre del analizador o importación | 4 | 244 |
| Procedencia pendiente | 23 013 | 10 855 |
| Total en el índice de esta ejecución | 23 823 | 11 102 |

El índice anterior de REA informó 11 334 funciones del Bridge. Ghidra produjo 11 102 registros individuales. La diferencia de 232 es entre analizadores. No se dispone de una correspondencia individual para adjudicar esas 232 filas.

El lector obtuvo 255 tablas Desktop respaldadas por `CompleteObjectLocator` de MSVC, tipos válidos, relocaciones y entradas ejecutables. Algunas entradas se comparten o son thunks. Se recuperaron 13 `QMetaObject` de revisión 12 con 343 propiedades, 593 métodos y 244 señales. Entre las clases verificadas figuran `VideoCanvasItem`, `SettingsViewModel`, `ProfileWorkspace`, `DeviceRouter`, `IosDeviceMonitor`, `IosTouchClient`, `CutFrameItem` y `AppController`. La tabla de `AppController` conserva 174 propiedades y 298 métodos. Los nombres y las firmas proceden del binario. [Formato de metadatos de Qt 6.8.3](https://github.com/qt/qtbase/blob/v6.8.3/src/corelib/kernel/qmetaobject_p.h)

La recuperación semántica se concentró en los límites del producto observables en el PE. Los cruces con `QQmlContext::setContextProperty` y los metaobjetos enlazan la UI con el C++. Los de Raw Input, D3D11, Media Foundation y audio sustentan los recorridos de [vídeo y audio](12_MOTOR_VIDEO.md) y [entrada](13_MOTOR_ENTRADA.md). El recuperador considera las referencias de importación como candidatas por su codificación y las comprueba mediante la descompilación en los cuatro casos citados. Las importaciones por sí solas no adjudican la autoría de una función.

El Desktop carece de entradas PE de depuración. Los nombres RTTI y Qt proporcionan cobertura parcial de símbolos y contratos. La encuesta de fuentes y símbolos primarios está en [03 · Código fuente original](03_CODIGO_FUENTE_ORIGINAL.md).

```powershell
python tools/phase3/native_inventory.py $desktop $catalog --ghidra $desktopFunctions
```

El comando requiere `pefile` y un TSV de `GhidraPhase2Inventory.java` con el SHA-256 del mismo binario. El lector valida el hash y genera las entradas de clasificación, importación, RTTI y metadatos. Para la comprobación manual se reutilizó `scripts/GhidraFunctionEvidence.java` contra el proyecto Ghidra del Desktop, en modo solo lectura.
