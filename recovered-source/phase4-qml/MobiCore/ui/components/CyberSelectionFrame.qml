// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import "../design"

Item {
    id: root
    property color bracketColor: (Theme).accent
    property color color: bracketColor
    property color borderColor: (Theme).borderFocus
    property real cutSize: (Theme).cutMd
    property real thickness: 1.0
    property real armLength: 8.0
    property real cutInset: 0.0
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (root).cutSize
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: "transparent"
        borderColor: (root).borderColor
        borderWidth: (root).thickness
        showCyberRail: true
        cyberRailColor: (root).bracketColor
    }
}
