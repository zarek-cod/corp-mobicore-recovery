// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import "../design"

Item {
    id: root
    property real size: 38.0
    property bool active: false
    property bool isHovered: (mouseArea).containsMouse
    signal clicked()
    implicitWidth: size
    implicitHeight: size
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (Theme).cutSm
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: ((root).active ? (Theme).surfaceElevated : ((root).isHovered ? (Theme).surfaceHover : (Theme).panel))
        borderColor: (((root).active || (root).isHovered) ? (Theme).controlBorderHover : (Theme).panelBorder)
        borderWidth: 1.0
        litCut: (root).active
    }
    CrispGearIcon {
        anchors {
            centerIn: parent
        }
        size: (Math).round(((root).size * 0.44))
        color: ((root).active ? (Theme).accent : ((root).isHovered ? (Theme).textPrimary : (Theme).textSecondary))
        spinning: false
    }
    MouseArea {
        id: mouseArea
        anchors {
            fill: parent
        }
        hoverEnabled: true
        cursorShape: (Qt).PointingHandCursor
        onClicked: { (root).clicked() }
    }
}
