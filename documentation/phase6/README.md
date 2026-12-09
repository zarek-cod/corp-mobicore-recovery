# Fase 6 · Recuperación funcional de Corp. MobiCore 1.0.2

Continúa desde el commit `93d9810782799a31934fd6c4ad1b1585c57d4f46` de la fase 5. Se verificaron los SHA-256 del instalador y siete componentes originales contra el inventario de extracción de fase 3. El acceso original sigue pendiente. [Matriz de recuperación](recovery-matrix.json) · [Verificación por artefacto](verification.json) · [Fase 5](../phase5/README.md)

| Componente | Trabajo verificado |
| --- | --- |
| Bridge y mapper iOS | Se recuperó la planificación del tick de `BridgeEngine` en `0x247c0`, con intervalo nominal de 2 ms y reajuste de la fecha prevista, y la proyección direccional de `UsbTouchMapper` en `0xb5f0` con rotación desactivada. Pasaron 17 aserciones con .NET y las mismas 17 en una compilación NativeAOT `win-x64`. El bucle completo, el transporte y la rama de rotación quedan pendientes. [Proyecto C#](../../tools/phase6/ios-mapper/) |
| Renderizado y vídeo Windows | `CutFrameItem` en `0x141a9d1d0` calculaba el recorte de cada esquina, el grosor del borde y el umbral de dibujo interior. Otras tres rutinas de la ruta de vídeo (`0x141a965c0`, `0x141a96160` y `0x141a96490`, direcciones virtuales) liberan hasta 15 referencias COM y limpian su estado. Ghidra y el desensamblado coinciden en las llamadas a la tercera entrada de cada tabla COM. CMake, MSVC y CTest aprobaron ambos ensayos. [Proyecto C++](../../recovered-source/phase6-cpp/) |
| Cursor Android | `PointersState` añadió ocho cuerpos recompilados, incluidos la asignación de identificadores y el ajuste de coordenadas y presión. Tres coinciden en texto de instrucciones Smali. Los ocho conservan las llamadas por cantidad y seis conservan su secuencia. Se comprobó la asignación de diez punteros en los dos modos de ID con entradas sintéticas. El total avanzó de 34 a 42 de 250 cuerpos concretos. El DEX original contiene además dos declaraciones abstractas y cero nativas. [Java editable](../../recovered-source/phase6-android/) · [Ensayo de asignación](../../tests/phase6/PointersStateTest.java) |
| QML | `PlatformSwitch.qml`, `PhoneTab.qml` y `LanguageTab.qml` recompilan con Qt 6.8.3 y coinciden en la comparación normalizada. El análisis recupera asignaciones con guardas y compara el cuerpo de un cierre con independencia de su índice en la tabla QV4. El recuento subió de 30 a 33 unidades completas, con 37 parciales y una estructural de 71. [QML editable](../../recovered-source/phase6-qml/) · [Herramienta](../../tools/phase6/qml_functional.py) |
| Instalador | `CHECKFREEDISKSPACE` (procedimiento IFPS 83, 63 instrucciones) verifica 250 MiB libres. `ISUNDERPROGRAMFILES` (15, 82 instrucciones) compara prefijos de Program Files de 64 y 32 bits. Inno Setup 6.7.0 compiló ambas rutinas con la salida desactivada. Se acumulan 22 rutinas editables compiladas de 55 cuerpos IFPS. [Pascal editable](../../recovered-source/phase6-pascal/) · [Ensayo de compilación](../../tests/phase6/disk_space_compile.iss) |

## Acceso y fuentes pendientes

Se consultaron los despliegues de 17 repositorios propios. Los 25 registros encontrados corresponden a tres repositorios y sus metadatos no identifican MobiCore. La búsqueda por nombres del producto en el correo conectado devolvió cero resultados. Las fases anteriores contrastaron dos instantáneas VSS, 28 árboles alternativos, 139 registros de Actions y los resultados del Drive conectado. Esas fuentes no han aportado un emisor, licencia válida, respaldo de servidor ni proyecto histórico compilable. [Forense de fase 5](../phase5/01_ACCESO_Y_FORENSE.md)

La lista de repositorios eliminados requiere la sesión del propietario. El navegador disponible para esta ejecución no abrió esa vista. En GitHub, la ruta del propietario es **Settings → Repositories → Deleted repositories**. Para proyectos de una organización, se abre **Settings → Deleted repositories** dentro de la organización. Si aparece un proyecto original, el nombre y el propietario bastan para identificar el respaldo. [Vista del propietario](https://github.com/settings/deleted_repositories) · [Guía de GitHub](https://docs.github.com/en/repositories/creating-and-managing-repositories/restoring-a-deleted-repository)

REA verificó 105 importaciones estándar y 18 diferidas en Sidecar, con `python315.dll` como dependencia diferida. El ejecutable contiene el cargador nativo y el material de fase 3 ubica los módulos propios en el búfer de inicio que recibe de Bridge. No se localizó ese material en los archivos disponibles. El entorno distribuido contiene CPython 3.15.2, `pymobiledevice3` 11.63.1 y `pywin32` 312. La fase 5 detectó metadatos de PyAV 19.0.2 sin módulo importable y dejó abierta la necesidad de PyAV en una sesión de MobiCore. [Arranque de Sidecar](../phase3/08_SIDECAR_PYTHON.md) · [Comprobación de dependencias](../phase5/02_IOS.md#cpython-de-sidecar-y-pyav)

La consulta USB detectó cero iPhone y ADB devolvió cero dispositivos Android. Las pruebas de activación, vídeo, audio e introducción de datos extremo a extremo requieren una sesión legítima del cliente original y los dispositivos conectados. La compilación disponible cubre los fragmentos documentados. Quedan pendientes los proyectos fuente históricos de C++, C#, Python, Java, QML e Inno Setup.

## Reproducción

Los ensayos C++ se ejecutaron con CMake 4.3.1-msvc1, MSVC 19.51.36260 y Windows SDK 10.0.26100.0. El fragmento iOS usó el SDK .NET 10.0.405 y el compilador NativeAOT 10.0.16. Para CMake, ejecutar desde una consola de desarrollador de Visual Studio x64.

```powershell
cmake -S recovered-source/phase6-cpp -B laboratory/phase6/build -DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded
cmake --build laboratory/phase6/build --config Release
ctest --test-dir laboratory/phase6/build -C Release --output-on-failure --timeout 15
dotnet run --project tools/phase6/ios-mapper/MapperEvidence.csproj
dotnet publish tools/phase6/ios-mapper/MapperEvidence.csproj -c Release -r win-x64 -p:PublishAot=true --artifacts-path laboratory/phase6/dotnet -o laboratory/phase6/aot
& ./laboratory/phase6/aot/MapperEvidence.exe
ISCC /O- tests/phase6/disk_space_compile.iss
```

Para QV4 se reutilizan las entradas de fase 5 con `tools/phase6/qml_functional.py` como exportador. Para Android se ejecuta `tools/phase5/android_cursor_java.py` con `--include-pointers-state` y un directorio de salida nuevo. Se usó JADX 1.5.7, javac 21.0.13.0.2, API Android 36.1 y D8 8.10.9-dev de Build Tools 36.0.0. Las instrucciones anteriores detallan las rutas de entrada. Se ejecutaron 34 pruebas Python de las fases 3 a 6. [QV4](../phase5/03_QML.md#reproducción-local) · [Android](../phase5/04_ANDROID.md#reproducción-local)

Las salidas de Ghidra, los manifiestos completos, los ejecutables de prueba y el inventario administrativo se guardaron en el laboratorio privado `MI PROYECTO IOS/laboratory/phase6/`.
