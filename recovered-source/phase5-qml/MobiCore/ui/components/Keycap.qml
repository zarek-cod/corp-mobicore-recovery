// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property string text: "F1"
    property bool active: false
    property bool compact: false
    property color keyColor: "#FFFFFF"
    implicitHeight: (compact ? 34 : 40)
    implicitWidth: (Math).max((compact ? 42 : 48), ((labelText).implicitWidth + (compact ? 18 : 24)))
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (Theme).cutXs
        cutTopLeft: true
        cutBottomRight: true
        fillColor: ((root).active ? (Theme).optionTileBgSelected : (Theme).surfaceElevated)
        borderColor: ((root).active ? (Theme).accent : (Theme).controlBorder)
        borderWidth: 1.0
        litCut: (root).active
        Behavior on fillColor {
            ColorAnimation {
                duration: (Theme).durationFast
            }
        }
        Behavior on borderColor {
            ColorAnimation {
                duration: (Theme).durationFast
            }
        }
    }
    function cleanKeyName(str) {
        if (!str) return ""
        var name = str.toUpperCase().trim()
        if (name.indexOf("KEY_") === 0) name = name.substring(4)
        if (name === "LEFTCTRL" || name === "RIGHTCTRL") return "CTRL"
        if (name === "LEFTSHIFT" || name === "RIGHTSHIFT") return "SHIFT"
        if (name === "LEFTALT" || name === "RIGHTALT") return "ALT"
        return name
    }
    Text {
        id: labelText
        anchors {
            centerIn: parent
        }
        text: cleanKeyName((root).text)
        font {
            family: (Typography).fontFamilyLabel
            pixelSize: ((root).compact ? (Typography).sizeMicro : (Typography).sizeCaption)
            weight: (Typography).weightSemiBold
            letterSpacing: 0.4
        }
        color: (root).keyColor
        horizontalAlignment: (Text).AlignHCenter
        verticalAlignment: (Text).AlignVCenter
        renderType: (Text).QtRendering
    }
}
