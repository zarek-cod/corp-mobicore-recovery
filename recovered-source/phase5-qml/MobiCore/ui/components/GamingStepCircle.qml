// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property int stepNumber: 1.0
    property int stateIndex: 0.0
    implicitWidth: 32.0
    implicitHeight: 32.0
    Layout.preferredWidth: 32.0
    Layout.preferredHeight: 32.0
    Layout.minimumWidth: 32.0
    Layout.maximumWidth: 32.0
    Layout.minimumHeight: 32.0
    Layout.maximumHeight: 32.0
    Layout.alignment: (Qt).AlignVCenter
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (Theme).cutXs
        fillColor: (((root).stateIndex === 2) ? (Theme).accent : (((root).stateIndex === 1) ? (Theme).optionTileBgSelected : (Theme).optionTileBg))
        borderColor: { if (((root).stateIndex === 3)) return (Theme).error; if (((root).stateIndex >= 1)) return (Theme).accent; return (Theme).controlBorder }
        borderWidth: 1.0
        CrispIcon {
            visible: ((root).stateIndex === 2)
            anchors {
                centerIn: parent
            }
            name: "check"
            size: 14.0
            color: (Theme).textOnAccent
        }
        CrispIcon {
            visible: ((root).stateIndex === 3)
            anchors {
                centerIn: parent
            }
            name: "close"
            size: 12.0
            color: (Theme).error
        }
        Text {
            visible: ((root).stateIndex < 2)
            anchors {
                centerIn: parent
            }
            text: ((((root).stepNumber < 10) ? "0" : "") + ((root).stepNumber).toString())
            font {
                family: (Typography).monoFontFamily
                pixelSize: 12.0
                weight: (Font).Medium
            }
            color: (((root).stateIndex === 1) ? (Theme).accent : (Theme).textMuted)
            renderType: (Text).QtRendering
        }
    }
}
