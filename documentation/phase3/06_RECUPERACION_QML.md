# Recuperación QML de MobiCore 1.0.2

El inventario parte de las 71 unidades QV4 originales vinculadas a su ruta de recurso en el ejecutable de escritorio. El extractor de fase 3 comprueba el SHA-256 de cada unidad y usa la enumeración de instrucciones de Qt 6.8.3 para decodificar su bytecode Moth. Conserva los desplazamientos, los operandos y las referencias que pueden resolverse con las tablas de la propia unidad. [Extractor QV4](../../tools/phase3/qv4_semantics.py) · [Formato original de Qt 6.8.3](https://github.com/qt/qtdeclarative/blob/v6.8.3/src/qml/common/qv4compileddata_p.h) · [Intérprete Moth de Qt 6.8.3](https://github.com/qt/qtdeclarative/blob/v6.8.3/src/qml/jsruntime/qv4vme_moth.cpp)

| Evidencia | Resultado |
| --- | ---: |
| Recursos con unidad original verificada | 71 |
| Funciones desensambladas | 8 554 |
| Instrucciones | 97 349 |
| Bloques básicos con destinos validados | 17 830 |
| Funciones con operaciones de manejo de excepciones o desenrollado explícitas | 15 |
| Enlaces de propiedades QML | 20 208 |
| Enlaces numéricos recuperados de la tabla de constantes | 3 538 |
| Enlaces con expresión simbólica recuperada | 4 819 |
| Lecturas directas de miembros de `appController` en el bytecode | 2 277 |

El grafo separa saltos condicionales, retornos y pasos secuenciales. Registra las instrucciones de manejo de excepciones y las etiquetas disponibles. La ruta de excepciones que depende del estado de la máquina virtual queda abierta. Las expresiones simbólicas abarcan literales, carga de ámbito y cadenas lineales de propiedades. Los cuerpos con llamadas, escrituras o flujo que excede ese subconjunto conservan su representación en instrucciones y bloques.

Las lecturas de `appController` enlazan cada acceso con su recurso QML, función, línea y posición de instrucción. Entre los miembros observados están `currentLanguage`, `settings`, `keymaps` y `devices`. En `PlatformSwitch.qml`, la expresión `router` contiene dos lecturas de `appController.devices`. Esta evidencia describe la interfaz que consume QML. Queda por resolver su correspondencia completa con implementaciones y firmas C++.

## Catálogo de idiomas

`I18nCatalog.js` contiene dos objetos originales, `ES` y `PT`, de 1 409 entradas cada uno. Los conjuntos de claves coinciden. Las claves provienen de las dos tablas `JSClass` y los valores del bloque inicial que carga cadenas y asigna los registros de cada objeto. Las funciones `es(en, vi)` y `pt(en, vi)` usan `Object.prototype.hasOwnProperty.call`. Buscan primero la clave inglesa, prueban la vietnamita cuando se proporcionó un valor y devuelven la cadena inglesa si no hay coincidencia. [Implementación de objetos literales de Qt 6.8.3](https://github.com/qt/qtdeclarative/blob/v6.8.3/src/qml/jsruntime/qv4runtime.cpp)

`I18n.qml` confirma la selección `vi`, `en`, `es` y `pt`. La función `t` devuelve directamente la cadena vietnamita o inglesa para las selecciones 0 y 1, usa los objetos de catálogo para 2 y 3, y devuelve la cadena inglesa en la ruta final. Las 24 instancias de objeto de `LanguageTab.qml` incluyen las cuatro opciones de idioma.

## Reproducción

Desde la carpeta que contiene este repositorio y `MI PROYECTO IOS`, use el inventario de fase 2, la copia de las unidades verificadas y el SDK de Qt 6.8.3. El lector de fase 2 usa `pefile`, disponible en las dependencias locales.

```powershell
$project = 'MI PROYECTO IOS'
$qt = "$project/dependencies/phase2/qt/6.8.3/msvc2022_64"
$env:PYTHONPATH = (Resolve-Path "$project/dependencies/tools/python").Path
$header = "$qt/include/QtQml/6.8.3/QtQml/private/qv4instr_moth_p.h"
python corp-mobicore-recovery/tools/phase3/qv4_semantics.py `
  "$project/laboratory/phase2/qv4-structure.json" `
  "$project/recovered-source/compiled/desktop" `
  $header "$project/laboratory/phase3/qt" `
  --qmlcachegen "$qt/bin/qmlcachegen.exe"
```

El laboratorio conserva `ir/`, `summary.json`, `translation-catalog.json`, `appcontroller-accesses.json` y los tres módulos visuales recuperados. [Recuperación visual](15_RECUPERACION_VISUAL.md)
