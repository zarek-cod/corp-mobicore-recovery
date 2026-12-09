# Fase 5 · Motores originales de Corp. MobiCore 1.0.2

La fase 5 recupera cuerpos y parámetros concretos de los artefactos originales. El instalador y los ejecutables de referencia conservan los hashes previos. El Desktop que figura instalado se verificó por SHA-256. La búsqueda administrativa incremental no localizó el emisor original ni una concesión válida. [Evidencia de acceso y respaldo](01_ACCESO_Y_FORENSE.md)

| Área | Avance y entregable |
|---|---|
| [Bridge y Sidecar](02_IOS.md) | 42 tipos asociados a MethodTables y 61 métodos a su código. C# editable de valores iniciales de perfil y proyección táctil, con 29 aserciones. Identificación separada de los módulos CPython y PyAV. |
| [Desktop original](05_DESKTOP.md) | 25 exportes de cuerpos. Fragmentos C++ de coordenadas, teclado y ratón, perfiles, selección de plataforma y parámetros WASAPI y Media Foundation. Tres ejecutables de prueba compilados y aprobados. |
| [Android](04_ANDROID.md) | 34 cuerpos Java de 11 clases recompilados y contrastados. Catorce conservaron las instrucciones Smali. La versión editable completa y la prueba física siguen pendientes. |
| [QML](03_QML.md) | Diez unidades adicionales con coincidencia normalizada. Total de 30 completas, 40 parciales y una estructural. |
| [Pascal del instalador](06_PASCAL.md) | 55 cuerpos indexados, 381 bloques y 17 rutinas adicionales compiladas con Inno Setup 6.7.0. |

Los [módulos QML adicionales](../../recovered-source/phase5-qml), [fragmentos C++](../../recovered-source/phase5-cpp), [rutinas Pascal](../../recovered-source/phase5-pascal) y [proyección y perfiles C#](../../tools/phase5/ios-profile) son editables. El árbol local `MI PROYECTO IOS/laboratory/phase5` conserva los cuerpos descompilados, el Java de trabajo, los manifiestos de comparación, los resultados parciales y las evidencias privadas. `evidence-integrity.json` conserva hashes de los resultados locales contrastados. El inventario de once archivos de herramientas por SHA-256 quedó en `herramientas de haciking/manifests/mobicore-phase5-tools.json` y como copia en el laboratorio. Se registraron las herramientas utilizadas y la evidencia REA.

La [matriz JSON](recovery-matrix.json) registra los denominadores de las comparaciones. En Windows se confirmaron las rutas y parámetros del motor mediante código. La validación de activación, persistencia, audio, vídeo, mapeo y reconexión requiere una sesión legítima del Desktop original. El 9 de diciembre de 2026 la consulta USB devolvió cero teléfonos. La comprobación física de transporte permanece en [la fase 3](../phase3/17_PRUEBAS_FISICAS.md).

Pasaron las 31 pruebas Python de las fases 3 a 5. Los tres ensayos C++ y el ensayo C# se ejecutaron sobre fragmentos recuperados con datos de prueba. Los informes de QML, Android y Pascal contienen los comandos de recompilación. Desde la raíz del repositorio se pueden ejecutar las pruebas con `pefile` y `binary-refinery` instalados.

```powershell
python -m unittest discover -s tests/phase5 -v
dotnet run --project tools/phase5/ios-profile/ProfileEvidence.csproj
```
