// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Controls.Basic
import "../design"

TextField {
    id: control
    implicitHeight: (Theme).fieldHeight
    leftPadding: (Spacing).sm
    rightPadding: (Spacing).sm
    topPadding: (Spacing).xs
    bottomPadding: (Spacing).xs
    selectByMouse: true
    hoverEnabled: true
    font {
        family: (Typography).fontFamily
        pixelSize: (Typography).sizeSmall
    }
    color: (Theme).textPrimary
    placeholderTextColor: (Theme).textMuted
    selectionColor: (Theme).accent
    selectedTextColor: (Theme).textOnAccent
    renderType: (Text).QtRendering
    background: CutFrame {
        cutSize: (Theme).cutSm
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: ((control).enabled ? (Theme).surfaceInset : (Theme).backgroundSecondary)
        borderColor: ((!(control).enabled) ? (Theme).borderDisabled : ((control).activeFocus ? (Theme).accent : ((control).hovered ? (Theme).controlBorderHover : (Theme).controlBorder)))
        borderWidth: 1.0
        Behavior on borderColor {
            ColorAnimation {
                duration: (Theme).durationFast
            }
        }
    }
}
