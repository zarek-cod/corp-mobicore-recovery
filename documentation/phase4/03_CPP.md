# 03 · Contratos C++ de interfaz y multimedia

El lector de fase 4 interpreta los nombres de tipos de `qmetatype.h` del SDK Qt 6.8.3, los nombres almacenados en el propio PE y los índices de señales de los metaobjetos. Recuperó el tipo de cada propiedad y todos los tipos de retorno y parámetros en las seis clases seleccionadas. Conserva índices, flags, señales, RVA y SHA-256 del binario. La fuente de las implementaciones C++ propias continúa pendiente. [Qt 6.8.3, metatipos](https://github.com/qt/qtbase/blob/v6.8.3/src/corelib/kernel/qmetatype.h) · [Inventario nativo de fase 3](../phase3/04_ANALISIS_CPP.md)

| Clase | Métodos | Propiedades | RVA de `qt_static_metacall` |
|---|---:|---:|---:|
| `VideoCanvasItem` | 19 | 13 | `0x1926fd0` |
| `ProfileWorkspace` | 48 | 13 | `0x1928020` |
| `ios::IosDeviceMonitor` | 12 | 12 | `0x1929310` |
| `SettingsViewModel` | 148 | 76 | `0x1929800` |
| `DeviceRouter` | 5 | 8 | `0x192c650` |
| `CutFrameItem` | 6 | 10 | `0x192daf0` |
| **Total** | **238** | **132** | |

## Implementación observada

- `VideoCanvasItem` conserva dos enteros de dimensiones en `this + 0x800` y `this + 0x804`. `videoRect` sale de cuatro campos de 64 bits desde `0x808`. Su dispatcher contiene la entrada de `handleMousePress(double, double, int)`, la ruta de movimiento y liberación, y las escrituras de captura y filtros. Estas observaciones cubren los campos de la ruta inspeccionada.
- `CutFrameItem` lee los `QColor` de relleno, borde y acento en `0x20`, `0x30` y `0x58`, el ancho y corte en `0x40` y `0x48`, los indicadores de esquina en `0x50`–`0x53` y `accentCut` en `0x54`. Los setters de color comparan antes de copiar, solicitan `QQuickItem::update` y emiten su señal. Los dos setters numéricos comparan la diferencia escalada con la menor magnitud. Se verificó el factor `1e12` en la constante de RVA `0x209a6a8` y se recuperó el predicado editable. [Código del predicado](../../recovered-source/phase4-cpp/CutFramePropertyMath.hpp)
- Ghidra 12.1.4 volvió a descompilar esos despachos, los de `SettingsViewModel` y `DeviceRouter`, y la rutina `0x1afdf10` de entrada. REA corroboró las 72 DLL y 1 835 entradas estándar de importación, sin tablas de carga retrasada en el Desktop, con evidencia `ev_114b3e75f26e651a97477fa7ce05a58a98547c4d1e844bdd46199ab4f575c931`. [Motor de vídeo de fase 3](../phase3/12_MOTOR_VIDEO.md)

Los listados descompilados, el JSON y el encabezado editable están en `MI PROYECTO IOS/laboratory/phase4/cpp`. El encabezado representa contratos y se compiló con MSVC en modo C++20. Se comprobó la firma de `handleMousePress` y el tipo y señal de `fillColor`. Las rutinas de la aplicación siguen pendientes de recompilación desde sus proyectos.

```powershell
python tools/phase4/qt_native_contracts.py $desktop $qtMetaTypeHeader $output
```
