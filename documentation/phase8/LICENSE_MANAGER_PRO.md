# License Manager Pro · Windows x64

El ejecutable local es `CorpMobiCoreLicenseManagerPro.exe`, compilado para Windows x64 y sin firma Authenticode. Tiene paneles de resumen, clientes, dispositivos, licencias, autoridades, historial, copias y configuración. La interfaz usa Tk 8.6 y comparte la implementación SQLite y Ed25519 de la fase 7. Se verificó el arranque del ejecutable, la creación de los ocho paneles, una emisión y verificación de prueba y la restauración de un respaldo. [Interfaz](../../tools/phase8/license_manager_gui.py) · [Núcleo](../../tools/phase7/license_manager_pro.py)

## Operación

1. En **Autoridades**, crea una autoridad con frase de paso. Para rotarla, selecciona una autoridad activa y usa **Rotar clave**. Retirar una autoridad impide emitir con ella y conserva la verificación histórica con su clave pública.
2. Registra un cliente y un dispositivo con el identificador SHA-256 que entregue la compilación autorizada del cliente.
3. En **Licencias**, emite un certificado con uno de los plazos predefinidos, días personalizados o vigencia perpetua. La fecha de inicio y vencimiento se muestran en hora local. Para renovar con otra autoridad, selecciona la sucesora activa.
4. Importa, verifica, exporta o revoca desde la misma vista. La renovación registra la revocación del certificado anterior. La distribución de revocaciones a futuras instalaciones y la integración con el cliente siguen pendientes.
5. **Copias de seguridad** verifica SQLite y restaura en un archivo nuevo. Conserva la frase de paso de las claves privadas cifradas. Una nueva carpeta de almacén usa permisos privados de usuario. [Permisos de creación de directorios](https://docs.python.org/3.12/library/os.html#os.mkdir)

El almacén predeterminado se crea debajo de `%LOCALAPPDATA%/CorpMobiCoreLicenseManagerPro/`. Se puede abrir un almacén de fase 7. Al abrirlo, la migración añade el estado de retiro a la tabla de autoridades.

La audiencia es `corp-mobicore-license-manager-pro/v1`. Estos certificados se verifican con la clave pública de la autoridad configurada y su contexto. La compatibilidad con la distribución original **1.0.2** sigue sin comprobarse.

## Compilación reproducible

La compilación se verificó con Python 3.12.10 x64, PyInstaller 6.22.3 y `cryptography` 46.0.5. Los hashes de las ruedas se contrastaron con PyPI antes de instalarlas en un entorno virtual de compilación. [PyInstaller](https://pypi.org/project/pyinstaller/) · [Dependencias fijadas](../../tools/phase8/requirements-win-x64.lock)

```powershell
$build = "$env:LOCALAPPDATA/MobiCoreProBuild"
py -3.12 -m venv "$build/venv"
$python = "$build/venv/Scripts/python.exe"
& $python -m pip install --only-binary=:all: --require-hashes -r tools/phase8/requirements-win-x64.lock
./tools/phase8/build-manager.ps1 -PythonExe $python -OutputRoot $build
& $python -m unittest discover -s tests/phase8
```

La prueba empaquetada recibe `--self-test` y una ruta JSON privada. Crea certificados sintéticos en una carpeta temporal y permite verificar el ejecutable sin usar datos administrativos reales. [Pruebas de seguridad](../../tests/phase8/test_manager_security.py)
