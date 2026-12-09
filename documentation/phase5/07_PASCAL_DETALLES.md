# Rutinas de idioma, disco y casillas del instalador

Se reconstruyeron cinco cuerpos en [WizardDetails.pas](../../recovered-source/phase5-pascal/WizardDetails.pas), a partir de 225 instrucciones del IFPS de 95 154 bytes con SHA-256 `2fceb304280ad16200bc1b2adbf784cad097a022a11fc9bbdfead3b8c9d01895`. La evidencia local identifica el inicio de cada rutina, sus saltos y llamadas en el desensamblado de fase 4. [Origen del IFPS](../phase4/05_INSTALADOR.md)

| Rutina | Instrucciones originales | Comportamiento reconstruido |
| --- | ---: | --- |
| `T4` | 19 | Selecciona inglés, español o portugués para los valores 1, 2 y 3. Usa vietnamita para los demás valores. |
| `DetectUiLanguage` | 71 | Lee `UILANG` en minúsculas. Reconoce `vi`, `en`, `es` y `pt`. En los otros casos consulta el identificador primario de Windows con máscara `$03FF` y usa inglés de forma predeterminada. |
| `DiskDetailsText` | 35 | Formatea la unidad, los MB disponibles y los MB mínimos en ese orden. Los cuatro textos Unicode coinciden con los literales del IFPS original. |
| `PaintCheckbox` | 53 | Omite un control de imagen nulo. Usa `check_on.bmp` o `check_off.bmp` de la extracción temporal según el estado. Se identificaron ambos archivos en el instalador, de 1 062 bytes cada uno. |
| `SyncCheckboxes` | 47 | Lee `Checked` de las casillas de acceso directo y lanzamiento cuando existen. Sincroniza la imagen correspondiente. |

Los nombres descriptivos de los globales conservan la asociación observada en el bytecode. El idioma corresponde al global 66. La unidad, el espacio disponible y el mínimo corresponden a 78, 76 y 77. Las dos casillas y sus imágenes corresponden a los pares 38/39 y 56/57. [GetUILanguage](https://jrsoftware.org/inno-setup/documentation/topic_isxfunc_getuilanguage.htm)

Pasaron la compilación aislada y la compilación junto con [WizardCallbacks.pas](../../recovered-source/phase5-pascal/WizardCallbacks.pas) usando ISCC 6.7.0 con `/O-`. La prueba conjunta declara los globales del anfitrión y proporciona definiciones vacías de `ApplyLanguage` y `SelectAction` para resolver referencias. La evidencia acredita compilación y correspondencia estática de este bloque. La ejecución del asistente completo sigue pendiente. Los informes están en `laboratory/phase5/installer/details`. [Opciones de ISCC](https://jrsoftware.org/inno-setup/documentation/topic_compilercmdline.htm)
