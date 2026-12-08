# Recuperación visual de MobiCore 1.0.2

Se obtuvieron tres módulos QML editables a partir de los recursos originales de la interfaz. El extractor conserva sus declaraciones, tipos, atributo de solo lectura y asignaciones. Qt 6.8.3 los recompiló y la comparación posterior confirmó valores, expresiones y metadatos de las 146 propiedades. La comparación se realizó en las unidades compiladas de los tres módulos. [Procedimiento QV4](06_RECUPERACION_QML.md) · [Compilador QML de Qt](https://doc.qt.io/qt-6/qtqml-qtquick-compiler-tech.html)

| Módulo original | Propiedades verificadas | Evidencia recuperada |
| --- | ---: | --- |
| `Theme.qml` | 106 | 75 literales de cadena, 21 constantes numéricas y 10 expresiones de referencia. Incluye color de fondo `#060B14`, acento `#0EA5FF`, radios y duraciones de 110, 180 y 280 ms. |
| `Typography.qml` | 33 | Familias Be Vietnam Pro, Chakra Petch y JetBrains Mono, además de escalas, pesos, espaciados y el modo de renderizado de texto. |
| `Spacing.qml` | 7 | Valores 4, 8, 12, 16, 24, 32 y 40, con sus nombres de propiedad originales. |

Los módulos editables se pueden inspeccionar en el repositorio. Las unidades de comparación están en `MI PROYECTO IOS/laboratory/phase3/qt/style/`. El inventario de la interfaz principal aporta 376 funciones y 898 enlaces de propiedades de `Main.qml`. La comprobación de los tres módulos valida la base visual a nivel de propiedades. La equivalencia de ventanas completas, animaciones y composición de vídeo requiere comparación con el ejecutable original en ejecución. [Theme.qml](../../recovered-source/phase3-qml/Theme.qml) · [Typography.qml](../../recovered-source/phase3-qml/Typography.qml) · [Spacing.qml](../../recovered-source/phase3-qml/Spacing.qml)
