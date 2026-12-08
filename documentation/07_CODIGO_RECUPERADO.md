# 07 · Código recuperado

| Resultado | Cantidad y ubicación |
|---|---|
| Carga útil original | 5.594 archivos. Véase [inventario](../laboratory/static-analysis/payload-sha256.csv). |
| Recursos incrustados | 95 registros de tres tablas RCC. Hay 15 TTF, cuatro PNG, cinco `qmldir` y 71 entradas QML/JS vacías. Véase [manifiesto RCC](../laboratory/static-analysis/rcc-desktop.json). |
| Interfaz compilada | 71 unidades QV4, 3.416.204 bytes y 8.554 registros de función con bytecode. Las unidades se extrajeron con SHA-256 individual. Véase [manifiesto QV4](../laboratory/static-analysis/qv4-desktop.json). |
| Código propio original editable del escritorio | No se localizó el texto C++, QML o JS del proyecto ni un árbol de compilación propio. Los `qmldir` permiten reconstruir las rutas y roles de vistas y componentes, incluido `ProAccessGateView`, `IosConnectPanel` y el editor de mapeos. |
| Código de dependencias en texto | 590 archivos `.py` de la biblioteca estándar y 3.129 en `ios/python/sp`, entre ellos pymobiledevice3. Los JAR de Android contienen código compilado como DEX. |
| Pseudocódigo | Exportación selectiva de Ghidra con referencia a su binario, dirección y hash. Se guardó en `laboratory/ghidra/` como evidencia, fuera de los recursos extraídos. |
| Reconstrucción manual | Ningún módulo de la aplicación reescrito durante la primera entrega. Los scripts guardados automatizan análisis del material original. |

RCC registra sus datos desde `qRegisterResourceData`. El script de extracción sigue tres argumentos RVA y decodifica los flags de compresión según Qt 6.8.3. Los archivos QML y JS de cero bytes son entradas originales del recurso. El contenido funcional que sí se pudo extraer está en unidades QV4 compiladas. Las unidades se identificaron por cabecera, versión de Qt y coherencia de sus tablas. El MD5 interno recalculado sobre los bytes distribuidos no coincidió con el almacenado. Se conservaron su SHA-256 y su rango en el ejecutable para repetir el análisis. [Formato RCC](https://github.com/qt/qtbase/blob/v6.8.3/src/tools/rcc/rcc.cpp) · [Formato QV4](https://github.com/qt/qtdeclarative/blob/v6.8.3/src/qml/common/qv4compileddata_p.h)

La recuperación de estilos, animaciones y traducciones textuales depende del análisis de esas unidades y de las tablas de cadenas nativas. El inventario prueba la existencia de componentes y nombres de función. La reconstrucción de su código editable y su equivalencia visual requieren comprobación adicional.

La [captura de recursos](../laboratory/static-analysis/captura-recursos.png) muestra cuatro imágenes extraídas a partir de los originales. Es una lámina de evidencias, sin ejecución de la interfaz.
