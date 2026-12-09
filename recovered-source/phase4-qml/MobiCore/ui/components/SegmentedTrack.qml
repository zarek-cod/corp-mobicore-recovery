// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    default property alias content: row.data
    property real spacing: 4.0
    implicitHeight: 48.0
    implicitWidth: ((row).implicitWidth + 8)
    Layout.fillWidth: true
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (Theme).cutMd
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: (Theme).surfaceInset
        borderColor: (Theme).panelBorder
        borderWidth: 1.0
    }
    RowLayout {
        id: row
        anchors {
            fill: parent
            margins: 4.0
        }
        spacing: (root).spacing
    }
}
