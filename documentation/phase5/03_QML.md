# Recuperación QML incremental con Qt 6.8.3

Diez componentes QML que habían quedado parciales alcanzaron coincidencia completa tras recompilarse con Qt 6.8.3. Las 71 unidades originales conservan registros con sus hashes. Setenta tienen candidato recompilado y una conserva el inventario estructural. La coincidencia se evalúa sobre la estructura y el bytecode normalizado descritos en la fase 4. [Criterios de fase 4](../phase4/02_QML.md) · [Exportador incremental](../../tools/phase5/qml_incremental.py)

| Medida | Fase 4 | Fase 5 |
| --- | ---: | ---: |
| Unidades con coincidencia completa | 20 | 30 |
| Unidades recompiladas parcialmente coincidentes | 50 | 40 |
| Registros estructurales | 1 | 1 |
| Enlaces de propiedades con coincidencia | 18 743 | 19 094 |
| Objetos con estructura coincidente | 5 313 | 5 325 |
| Métodos QML con bytecode coincidente | 20 | 40 |
| Expresiones y manejadores simbólicos | 7 186 | 7 456 |

Los nuevos candidatos completos son `Keycap.qml`, `HexNutButton.qml`, `StepRow.qml`, `GamingIconButton.qml`, `GamingCard.qml`, `GamingToggle.qml`, `GamingStepCircle.qml`, `GamingSidebarButton.qml`, `UnsavedProfileDialog.qml` y `ProBadge.qml`.

La nueva pasada recupera el bloque de retornos de los enlaces de propiedades con varias salidas y los manejadores de eventos con el contexto que genera Qt. También identifica la convergencia de dos ramas que eligen literales antes de continuar con una llamada o una operación. La reconstrucción de las condiciones conserva su cortocircuito. El caso `Keycap.qml` recompila con el normalizador de etiquetas de teclado recuperado de sus llamadas, literales y constantes. [Intérprete Moth de Qt 6.8.3](https://github.com/qt/qtdeclarative/blob/v6.8.3/src/qml/jsruntime/qv4vme_moth.cpp)

La validación de la interfaz completa en ejecución sigue pendiente. El manifiesto conserva las diferencias y omisiones de los 40 candidatos parciales. Entre ellas quedan cierres, bucles, funciones que construyen determinados SVG y llamadas con dependencias de aplicación.

## Reproducción local

```powershell
$project = 'MI PROYECTO IOS'
$qt = "$project/dependencies/phase2/qt/6.8.3/msvc2022_64"
$env:PYTHONPATH = (Resolve-Path "$project/dependencies/tools/python").Path
python corp-mobicore-recovery/tools/phase5/qml_incremental.py `
  "$project/laboratory/phase2/qv4-structure.json" `
  "$project/recovered-source/compiled/desktop" `
  "$qt/include/QtQml/6.8.3/QtQml/private/qv4instr_moth_p.h" `
  "$project/laboratory/phase5/qml" --qmlcachegen "$qt/bin/qmlcachegen.exe"
python -m unittest discover -s corp-mobicore-recovery/tests/phase5 -p 'test_qml_incremental.py'
```

Las fuentes candidatas y sus unidades de comparación están en `laboratory/phase5/qml/source/` y `laboratory/phase5/qml/compiled/`. El archivo `manifest.json` registra su cobertura y SHA-256 por unidad.
