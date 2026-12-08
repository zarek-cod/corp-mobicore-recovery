# MobiCore Recovery 0.2.0

Cliente de desarrollo x64 para Windows. Incluye una autoridad propia Ed25519, perfiles locales y conexión a scrcpy mediante dispositivos ADB autorizados. La vista iOS consulta el servicio usbmux de Windows. Los once QML de este directorio se escribieron para la reconstrucción. La evidencia extraída de la distribución original se conserva bajo `recovered-source/` y en el laboratorio local.

## Abrir en Visual Studio

1. Instala Visual Studio 2026 con las herramientas de escritorio C++ x64, CMake, Ninja y el SDK Windows. Usa Qt 6.8.3 para MSVC x64.
2. En una consola de desarrollador x64, define `MOBICORE_QT_PREFIX` con la carpeta de Qt `6.8.3/msvc2022_64`, `MOBICORE_CRYPTO_DLL` con la ruta a una DLL Windows x64 de OpenSSL 3 y `MOBICORE_PYTHON` con un Python que tenga `cryptography`. Para iOS, el Python que se configure en la aplicación requiere `pymobiledevice3==11.63.1`.
3. Abre esta carpeta mediante **Archivo → Abrir → Carpeta**. Selecciona el preset `windows-release` y el destino `MobiCoreRecovery`.

En la estación de recuperación también está configurado el preset local `windows-lab`, con las rutas instaladas de Qt, Ninja, Python y OpenSSL.

El laboratorio reutiliza una copia local de OpenSSL 3.6.5 de la distribución inspeccionada. También funciona con una compilación compatible de OpenSSL 3 instalada por separado. La aplicación toma la DLL situada junto al ejecutable.

## Compilar y probar

```powershell
.\tools\build-windows.ps1 -QtPrefix $env:MOBICORE_QT_PREFIX `
  -CryptoDll $env:MOBICORE_CRYPTO_DLL -Python $env:MOBICORE_PYTHON -Test -Package
```

El script inicializa el compilador de Visual Studio y llama a CMake, Ninja y CTest. `-Rebuild` fuerza una compilación limpia. `-Package` despliega Qt junto al ejecutable mediante `windeployqt` y genera `dist/MobiCoreRecovery-0.2.0-win-x64/bin/MobiCoreRecovery.exe`. `tools/package-windows.ps1 -Archive <ruta.zip>` crea el ZIP con un instalador local de PowerShell, avisos y SHA-256 por archivo. [Despliegue de Qt en Windows](https://doc.qt.io/qt-6.8/windows-deployment.html)

## Activar el cliente de desarrollo

```powershell
.\tools\enroll-developer.ps1 `
  -Executable .\dist\MobiCoreRecovery-0.2.0-win-x64\bin\MobiCoreRecovery.exe `
  -Python $env:MOBICORE_PYTHON `
  -AndroidTools <carpeta-de-scrcpy-4.1> -IosPython $env:MOBICORE_PYTHON
```

El script crea una autoridad local, cifra la clave privada, emite un certificado para el identificador de desarrollo del equipo y comprueba la firma offline. Guarda los secretos fuera del repositorio, bajo el perfil local con permisos del usuario. El certificado de desarrollo tiene vigencia inicial de 90 días. `tools/dev_authority.py issue` permite renovar con la misma autoridad.

La compilación de desarrollo confía en la clave pública elegida por el propietario. Su certificado usa una audiencia propia, identificador de equipo y ventana de vigencia. El mecanismo fue creado para esta reconstrucción y carece de integración con 1.0.2.

## Usar los módulos

- En **Conexión**, consulta ADB y selecciona un Android con estado `device`. También se listan dispositivos conectados por Wi-Fi mediante ADB con autorización previa. La aplicación no inicia emparejamientos por red.
- En **Transmisión**, elige resolución y audio y abre la ventana externa de scrcpy. Con un perfil seleccionado, el panel de mapeo envía toques ADB a la sesión activa al recibir las teclas configuradas mientras tiene foco.
- En **Perfiles**, define las dimensiones de la pantalla, asigna teclas a posiciones normalizadas y guarda el perfil. El archivo JSON local se escribe de forma atómica. También se puede importar un perfil JSON con `--import-profile`.
- En **iPhone y iPad**, consulta usbmux local. El módulo de esta versión cubre detección. Vídeo, audio y entrada iOS siguen pendientes de un transporte validado con un dispositivo propio.

Véase el [informe de avances y bloqueos](../documentation/12_FASE_2_AVANCES.md).
