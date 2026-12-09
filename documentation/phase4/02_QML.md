# Recuperación de las unidades QML y JavaScript

De las 68 unidades pendientes de la fase anterior, 17 alcanzaron coincidencia completa en la comparación normalizada, 50 se recompilaron como candidatos parciales y una se documentó a nivel estructural. La pasada incluyó los tres módulos visuales ya comprobados en fase 3. Qt 6.8.3 recompiló 70 candidatos de las 71 unidades originales analizadas por SHA-256. [Recuperación QML de fase 3](../phase3/06_RECUPERACION_QML.md) · [Herramienta de fase 4](../../tools/phase4/qml_recovery.py)

| Resultado | Cobertura |
| --- | ---: |
| Unidades con registro semántico o estructural | 71 |
| Candidatos recompilados con coincidencia completa | 20 |
| Candidatos recompilados con coincidencia parcial | 50 |
| Unidad con registro estructural | 1 |
| Funciones originales inventariadas | 8 554 |
| Expresiones simbólicas recuperadas | 7 186 |
| Objetos con estructura coincidente | 5 313 de 5 458 |
| Enlaces de propiedades coincidentes | 18 743 de 20 208 |
| Métodos QML con bytecode normalizado coincidente | 20 |

## Qué se verificó

El exportador combina las tablas QV4 de objetos, declaraciones, señales, enumeraciones, alias, componentes internos y asignaciones con el grafo de control de fase 3. Reconstruye expresiones acotadas a las operaciones que puede justificar por su secuencia de evaluación, como las lecturas de propiedades, comparaciones, operaciones aritméticas, llamadas y bifurcaciones. El candidato deja un comentario donde la expresión o declaración requiere más trabajo. Las 8 204 asignaciones QML de script tenían vacío el campo de texto fuente.

En QML, la coincidencia completa exige igualdad de las importaciones, flags y recuento de funciones. También requiere igual estructura de objetos, declaraciones, asignaciones y métodos. Los destinos de salto se comparan por índice de instrucción. Las cadenas, búsquedas y constantes se comparan por valor para usar sus referencias como evidencia a través de la recompilación. Para las bibliotecas de catálogo JavaScript se comprueban los mapas con sus claves en orden, las firmas, el bytecode normalizado de sus funciones auxiliares y los flags de unidad. La comprobación cubre el resultado compilado y carece del texto fuente histórico, sus comentarios y su formato. [Formato de Qt 6.8.3](https://github.com/qt/qtdeclarative/blob/v6.8.3/src/qml/common/qv4compileddata_p.h)

Pasaron los 14 componentes QML `ModeChip`, `GamingStepConnector`, `GamingStatusBadge`, `GamingHeroBanner`, `GamingSectionCard`, `GamingLoadingIndicator`, `HexagonKeyLogo`, `MobiCoreBrandBanner`, `CornerBrackets`, `CyberSelectionFrame`, `TacticalBackdrop`, `GamingTextField`, `DeckSectionHeader` y `SegmentedTrack`. En `I18n.qml` coincidieron los cuatro métodos. `I18nCatalog.js` conserva dos mapas de 1 409 claves. `EditorStrings.js` conserva 401 entradas para cada uno de sus mapas inglés, español y portugués. Los tres módulos validados en fase 3 son `Theme.qml`, `Typography.qml` y `Spacing.qml`.

`IosConflictText.js` conserva cuatro métodos con bytecode coincidente. El manifiesto identifica los que necesitan trabajo adicional. Los módulos de mayor tamaño también mantienen pendientes en sus manejadores, bucles y llamadas complejas. `ProAccessGateView.qml` quedó en el inventario estructural. La presentación efectiva de la aplicación completa y el comportamiento de sus dependencias nativas quedan fuera de esta comparación estática.

## Reproducción local

Desde la carpeta que contiene el repositorio y `MI PROYECTO IOS`, ejecute el exportador con el SDK de Qt 6.8.3 y el inventario de fase 2.

```powershell
$project = 'MI PROYECTO IOS'
$qt = "$project/dependencies/phase2/qt/6.8.3/msvc2022_64"
$env:PYTHONPATH = (Resolve-Path "$project/dependencies/tools/python").Path
python corp-mobicore-recovery/tools/phase4/qml_recovery.py `
  "$project/laboratory/phase2/qv4-structure.json" `
  "$project/recovered-source/compiled/desktop" `
  "$qt/include/QtQml/6.8.3/QtQml/private/qv4instr_moth_p.h" `
  "$project/laboratory/phase4/qml" --qmlcachegen "$qt/bin/qmlcachegen.exe"
python -m unittest discover -s corp-mobicore-recovery/tests/phase4 -p 'test_qml_recovery.py'
```

El manifiesto local `laboratory/phase4/qml/manifest.json` registra rutas, hashes y estado por unidad. La carpeta `semantic/` conserva las observaciones y las diferencias de recompilación. Las carpetas `source/` y `compiled/` contienen los candidatos editables y sus unidades QV4 recompiladas.
