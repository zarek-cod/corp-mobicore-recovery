# 08 · Sidecar Python original

`MobiCoreIosSidecar.exe` es un PE AMD64 de **332.800 bytes** con subsistema de consola y entrada en RVA `0x18bc0`. Su SHA-256 es `de07ef2e80113e0b82048f9cda8ab10ae3d9673b3ffa038ccf7495c1d2f27ca6`. El archivo de manifiesto solicita `asInvoker`. La inspección identificó un lanzador nativo que carga CPython 3.15 y consume objetos de código en memoria.

## Procedencia y búsqueda de fuente

- `python/Lib` tiene 590 archivos `.py` de la biblioteca estándar y `python/sp` contiene 87 distribuciones declaradas y 3.129 archivos `.py`. Entre ellas están pymobiledevice3 11.63.1, PyAV 19.0.2 y pywin32 312. Los conteos corresponden al entorno Python, con el inventario separado del código de producto. [Distribución pymobiledevice3 11.63.1](https://pypi.org/project/pymobiledevice3/11.63.1/)
- El PE carece de overlay. Su directorio de recursos tiene 18 entradas, entre ellas 14 PNG que representan dos conjuntos del mismo icono, dos directorios de iconos, el bloque de versión y el manifiesto. La entropía `7,984` de `.rsrc` concuerda con los PNG comprimidos.
- La búsqueda de cabeceras de ZIP, GZip, XZ, BZip2, 7zip, Zstandard y de la marca de PyInstaller produjo cero coincidencias en el PE. La inspección de recursos y overlay no produjo un módulo de aplicación extraíble. No se recuperó código Python propio en formato fuente.

## Inicialización y carga en memoria

1. El punto de entrada CRT llega a `0x140013000`. Se validan prerrequisitos locales y se leen los argumentos con `GetCommandLineW` y `CommandLineToArgvW`.
2. La función `0x14000bb80` comprueba parámetros de arranque y encuadra la entrada del canal heredado. El resultado de rechazo provoca `MOV R13D, 0xC0000429` en `0x140013134`, antes de cargar Python.
3. El paso siguiente establece el entorno Python, llama a `SetDllDirectoryW` y a `Py_InitializeEx(0)`. La tabla de imports diferidos apunta a `python315.dll`. El PE también resuelve API de Python mediante `GetProcAddress`.
4. `0x14000a720` consume el búfer de inicio, obtiene `zlib.decompress` en CPython y procesa los objetos de código. Bridge obtiene ese material del estado que procede de la verificación del inicio, lo encuadra y lo envía por un pipe heredado. La ejecución usa `PyImport_ExecCodeModuleEx` y `PyEval_EvalCode`. [API de importación de CPython 3.15](https://docs.python.org/3.15/c-api/import.html)
5. Hay otro `0xC0000429` en `0x140014de4` después de entrar en la preparación de Python. La ejecución aislada sin argumentos concuerda con el primer rechazo. Se reprodujo en **28 ms** con el canario de aislamiento activo.

Como control diferencial se lanzó el `python.exe` original del paquete bajo el mismo AppContainer y con el mismo canario. Permaneció activo durante los **2.247 ms** de observación y cargó `python315.dll`, `python3.dll` y extensiones como `_ctypes.pyd`. El observador cerró el proceso al finalizar la prueba. Esto confirma que el intérprete del paquete puede iniciar bajo esas condiciones y acota el diagnóstico del Sidecar a su propio flujo de arranque.

La inspección localiza la carga de los módulos originales en el canal entre procesos. Quedan pendientes el origen anterior a Bridge del material de arranque, los módulos resultantes y los nombres de los manejadores.

La herramienta `tools/phase3/ios_sidecar_inventory.py` produce el inventario estructural a partir de la copia de Sidecar y la raíz Python instalados. El laboratorio conserva `sidecar-inventory.json`, `sidecar-bootstrap.txt`, `sidecar-gates.txt`, `sidecar-no-args-appcontainer.json` y `python-control-appcontainer.json`.
