// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property bool isElevated: false
    property bool isInteractive: false
    property bool isHovered: (mouseArea).containsMouse
    property real cutSize: (Theme).chamferLg
    property color cardColor: (isElevated ? (Theme).surfaceElevated : (Theme).surfaceCard)
    property color borderColor: ((isInteractive && isHovered) ? (Theme).controlBorderHover : (Theme).border)
    property real borderWidth: 1.0
    default property alias content: innerContainer.data
    signal clicked()
    clip: false
    Layout.fillWidth: true
    Layout.preferredHeight: implicitHeight
    implicitWidth: 320.0
    implicitHeight: (Math).max(60, ((((innerContainer).childrenRect).y + ((innerContainer).childrenRect).height) + (Spacing).md))
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (root).cutSize
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: (root).cardColor
        borderColor: (root).borderColor
        borderWidth: (root).borderWidth
        z: -1.0
    }
    Item {
        id: innerContainer
        anchors {
            fill: parent
        }
        clip: false
        z: 1.0
    }
    MouseArea {
        id: mouseArea
        anchors {
            fill: parent
        }
        z: 0.0
        enabled: (root).isInteractive
        hoverEnabled: (root).isInteractive
        cursorShape: ((root).isInteractive ? (Qt).PointingHandCursor : (Qt).ArrowCursor)
        onClicked: { if ((root).isInteractive) { (root).clicked() } }
    }
}
