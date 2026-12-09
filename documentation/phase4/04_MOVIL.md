# 04 · Código y artefactos móviles

La fase 4 recuperó las declaraciones C# conservadas por NativeAOT, verificó la procedencia de los componentes Python y reensambló las 41 clases del cursor Android a partir de Smali editable. El laboratorio conserva las exportaciones de trabajo, los binarios de ensayo, los hashes y los registros de compilación en `laboratory/phase4/movil/`.

## iOS Bridge · metadatos C#

El registro de ensamblado del PE declara **`MobiCoreIosBridge` 1.0.2.0**. Se recorrieron las declaraciones y tipos anidados de su ámbito en la sección **313**, con 107.026 bytes desde RVA `0x240900` y la firma NativeFormat `0xDEADDFFD`. El lector obtuvo **45 tipos** verificables. A diferencia de las 1.765 cadenas rehidratadas en la fase 3, esta evidencia vincula clases, propiedades, tipos de propiedades y nombres de métodos con sus registros de declaración. Los offsets de esta tabla corresponden al inicio de la sección. [Formato NativeFormat en .NET](https://source.dot.net/System.Private.CoreLib/src/runtime/src/coreclr/tools/Common/Internal/Metadata/NativeFormat/NativeFormatReaderGen.cs.html)

| Declaración | Offset | Datos preservados |
| --- | --- | --- |
| `MobiCoreIosBridge.Program` | `0x1e87` | Nombre `Main` y dos tipos anidados. |
| `MobiCoreIosBridge.BridgeOptions` | `0x498e` | Nombre y registro de tipo. La tabla de miembros reflejados está vacía. |
| `MobiCoreIosBridge.BridgeEngine` | `0x49ab` | Nombre y tres tipos anidados generados por el compilador. La tabla de miembros reflejados del tipo principal está vacía. |
| `UsbTouch.UsbTouchMapper` | `0x4a2a` | Registro de tipo, `Contact` y otros 13 tipos anidados. |
| `BleHid.Core.TouchGameProfile` | `0x8aab` | Siete propiedades, 14 accesores y constructor. |
| `MobiCoreIosBridge.ToolRunner.Op` | `0x8808` | Nueve nombres de campo, entre ellos `Down`, `Move`, `Up` y `Wait`. |

Se recuperaron **28 firmas de propiedades** del perfil táctil. En la raíz, `Orientation` y `ToggleKey` son `System.String`, `Aspect` es `System.Double` y `DragShot` es `System.Nullable<System.Boolean>`. `Joystick` y `Look` referencian los tipos anidados respectivos. `Buttons` es `List<TouchGameProfile.TouchButton>`. `JoystickZone` declara diez propiedades, `LookZone` cinco y `TouchButton` seis. Sus firmas conservan tipos concretos, entre ellos coordenadas `Double` y opciones de botón `Hold` y `Aim` de tipo `Nullable<Boolean>`. El contrato JSON exacto y los valores predeterminados requieren evidencia adicional.

En el motor nativo, las tres tareas nombradas en la fase 3 quedaron vinculadas a destinos concretos. La rutina `0x140020140` registra `sidecar-rx` con delegado a `0x1400231c0`, `bridge-touch-tick` con destino `0x1400247c0` y `bridge-housekeeping` con destino `0x140026460`. Tras crearlas, la misma rutina entra en el bucle de recepción y despacho. Estos destinos provienen de referencias nativas de Ghidra y sirven para localizar el motor aunque la tabla de reflexión del tipo no preserve todos sus miembros.

El PE contiene declaraciones parciales y código máquina. El proyecto `.csproj` y los cuerpos originales C# siguen sin localizarse. No se ha demostrado ejecución de vídeo o control mediante el original en esta fase. [Lector reproducible de metadatos](../../tools/phase4/bridge_type_metadata.py)

## iOS Sidecar · Python 3.15.2 y dependencias

`python315.dll` declara **3.15.2**. El ZIP oficial embebible AMD64 de esta versión coincide con el SHA-256 publicado por Python.org. Al comparar sus 39 entradas con las ubicaciones `python/` y `python/DLLs/` del instalador, **33** coincidieron byte por byte, incluidos `python.exe`, `python315.dll` y `python3.dll`. Dos rutas de nombre equivalente difieren, `python315._pth` y `libtommath.dll`, y cuatro entradas del ZIP están ausentes en esas rutas. El instalador conserva la biblioteca estándar como árbol `Lib/`. [Python 3.15.2](https://www.python.org/downloads/release/python-3152/)

Se descargaron ruedas oficiales sin instalarlas y se verificó cada SHA-256 contra el registro de PyPI. La comparación fue contra la extracción fresca de MobiCore 1.0.2.

| Distribución y etiqueta de rueda | Comparación con la extracción |
| --- | --- |
| `pymobiledevice3 11.63.1` · `py3-none-any` | Los **272** archivos bajo `pymobiledevice3/` son idénticos. Coinciden otros 18 en `misc/` y `overrides/` y cinco en `.dist-info`. Solo difiere `RECORD`. [PyPI](https://pypi.org/project/pymobiledevice3/11.63.1/) |
| `av 19.0.2` · `cp312-abi3-win_amd64` | La metadata queda en `av-19.0.2.dist-info`, con ocho archivos coincidentes y `RECORD` modificado. Los **220** archivos de `av/` y **23** de `av.libs/` faltan en la extracción, la copia instalada y el inventario de archivos del instalador. [PyPI](https://pypi.org/project/av/19.0.2/) |
| `pywin32 312` · `cp315-cp315-win_amd64` | Coinciden **408** archivos en total, incluidos 12 de metadatos. Faltan 200 archivos de la rueda en `sp/` y dos se distribuyen a ubicaciones ajenas a `site-packages`. Solo difiere `RECORD` entre rutas presentes. [PyPI](https://pypi.org/project/pywin32/312/) |

Los archivos coincidentes de pymobiledevice3 son código de su publicación oficial. La mención de PyAV en la fase 3 corresponde a sus metadatos de distribución. El Sidecar propio conserva su lanzador nativo y la ruta de evaluación Python identificada en fase 3. Su proyecto y sus módulos fuente propios siguen sin localizarse. [Comparador de ruedas](../../tools/phase4/compare_python_wheels.py)

## Android · Java, Smali y recompilación

| Entregable de laboratorio | Resultado |
| --- | --- |
| `cursor-java/phase2-evidence-source/` | Copia editable de los **32 Java** exportados por JADX 1.5.7. `control/e.java`, la vista que dibuja el bitmap del cursor, compiló con javac 21.0.13, API Android 36.1 y D8 de Build Tools 36.0.0. La compilación completa falló en cuerpos incompletos de la decompilación, con errores sintácticos como `?? r10` en `ControlChannel.java:492`. |
| `cursor-roundtrip-verified/original/` y `roundtrip.dex` | Baksmali 3.0.10 exportó **41** clases Smali. Smali reensambló el DEX y una segunda descompilación produjo los mismos **41** archivos Smali con los mismos SHA-256. El DEX original tiene 120.580 bytes y el reensamblado 132.296 bytes. Coincide la representación Smali de ambos y difiere el binario. [Smali y Baksmali 3.0.10](https://github.com/google/smali/releases/tag/3.0.10) |
| `scrcpy-fa57d7c-licensed-source.zip` y `scrcpy-manual-reference/scrcpy-reference.zip` | Archivo editable con **91 Java** propios del servidor upstream exacto y su licencia. Se compiló la revisión `fa57d7c6b47139797a8e103f87719740718887d4` con AIDL, javac 21.0.13 y D8 siguiendo la ruta manual de upstream. El DEX resultante tiene **165** clases frente a las **1.246** del servidor oficial distribuido, cuyo JAR coincide con el que traía el instalador. La verificación confirma una compilación de referencia y deja pendiente reproducir el empaquetado de distribución completo. [Fuente upstream exacta](https://github.com/Genymobile/scrcpy/commit/fa57d7c6b47139797a8e103f87719740718887d4), [D8](https://developer.android.com/tools/d8) |

La copia recuperada de VSS 3 llamada `mobicore-cursor.jar` carece de directorio ZIP legible y muestra tramos a cero. Su cabecera local y los primeros **20.480** bytes de contenedor coinciden con la copia canónica. Al inflar únicamente el prefijo conservado se recuperaron **38.992** bytes de DEX idénticos al original en ese mismo rango. La corriente DEFLATE se interrumpe antes de completar el miembro. Con esa evidencia, la copia aporta un prefijo verificable y queda sin demostrar una segunda revisión recuperable. El VSS 4 verificó el mismo SHA-256 que el cursor distribuido.

Las pruebas Android son de compilación, desensamblado y comparación estática. El JAR de cursor distribuido sigue siendo el artefacto ejecutable original disponible. La validez del cursor recompilado en un dispositivo Android y la recuperación de su proyecto Java completo quedan pendientes.

[Herramienta de reensamblado DEX](../../tools/phase4/roundtrip_cursor_dex.ps1) · [Compilación manual de scrcpy](../../tools/phase4/build_scrcpy_reference.ps1)
