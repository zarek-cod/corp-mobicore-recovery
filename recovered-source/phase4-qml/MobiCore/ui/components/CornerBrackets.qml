// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import "../design"

Item {
    id: root
    property color bracketColor: (Theme).accent
    property color primaryColor: bracketColor
    property color secondaryColor: (Theme).accent
    property alias color: root.bracketColor
    property real armLength: 10.0
    property real thickness: 1.0
    property real cutInset: 0.0
    property real offset: 0.0
    property bool oppositeCornersOnly: false
    property bool showTopLeft: false
    property bool showBottomRight: false
    property bool showTopRight: false
    property bool showBottomLeft: false
    clip: false
    anchors {
        fill: parent
    }
    CyberSelectionFrame {
        anchors {
            fill: parent
        }
        bracketColor: (root).bracketColor
        thickness: (root).thickness
    }
}
