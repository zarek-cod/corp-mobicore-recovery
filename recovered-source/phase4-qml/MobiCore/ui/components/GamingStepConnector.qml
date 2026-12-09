// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import "../design"

Item {
    id: root
    property bool active: false
    implicitWidth: 32.0
    implicitHeight: 28.0
    Rectangle {
        anchors {
            centerIn: parent
        }
        width: 1.0
        height: (parent).height
        color: ((root).active ? (Theme).accent : (Theme).controlBorder)
        Behavior on color {
            ColorAnimation {
                duration: (Theme).durationFast
            }
        }
    }
}
