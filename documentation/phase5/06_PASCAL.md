# 06 · Control de flujo y rutinas originales del asistente

El lector de fase 5 procesó los 55 cuerpos internos del IFPS original, con SHA-256 `2fceb304280ad16200bc1b2adbf784cad097a022a11fc9bbdfead3b8c9d01895`. El catálogo de 381 bloques conserva offsets, saltos, llamadas, registros de manejo de excepciones y hash por cuerpo. Se verificaron siete callbacks directamente en su secuencia de opcodes, tipos, operandos y destino.

| Recuperación | Evidencia |
|---|---|
| Instalar, reparar y desinstalar | Los callbacks pasan los valores 0, 1 y 2 a `SelectAction`. Se recuperó el despacho de interfaz. El código de las acciones se mantiene en los listados del IFPS. |
| Idioma | Los callbacks VI, EN, ES y PT pasan 0, 1, 2 y 3. `SetUiLanguage` escribe el estado y llama a `ApplyLanguage` cuando el valor cambia. `ShowLanguageSwitcher` recupera la escritura de visibilidad del panel. |
| Casillas y cancelación | Los dos callbacks alternan `Checked` y llaman a `SyncCheckboxes`. `CancelButtonClick` escribe `Confirm := False` y `Cancel := True`, en ese orden. |
| Detalles del asistente | Se recuperaron otros cinco cuerpos de idioma, espacio en disco y pintado de casillas. Incluyen cuatro literales Unicode y dos BMP contrastados con la extracción. [Evidencia de los cinco cuerpos](07_PASCAL_DETALLES.md) |

Hay **17 rutinas editables adicionales**. `WizardCallbacks.pas` y `WizardDetails.pas` compilaron juntos con Inno Setup 6.7.0, con salida desactivada mediante `/O-`. El fixture declara controles equivalentes y stubs para `ApplyLanguage` y `SelectAction`. La lógica del ISS histórico completo, incluidas las rutinas de instalación, sigue disponible en distinto grado de desensamblado. [Callbacks](../../recovered-source/phase5-pascal/WizardCallbacks.pas) · [Detalles](../../recovered-source/phase5-pascal/WizardDetails.pas)

```powershell
python tools/phase5/ifps_control_flow.py $compiledCode $flowInventory
```

El inventario, las unidades de compilación y los registros quedan en `laboratory/phase5/installer` local. El [reensamblado de fase 4](../phase4/05_INSTALADOR.md) conserva la referencia con igualdad de SHA-256.
