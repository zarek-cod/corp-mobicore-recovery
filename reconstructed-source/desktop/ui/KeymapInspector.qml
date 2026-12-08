import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: root
    property var bindings: []
    signal removeRequested(string key)
    Label { text: "Asignaciones"; font.pixelSize: 17 }
    ListView {
        Layout.fillWidth: true; Layout.fillHeight: true; clip: true
        model: root.bindings
        delegate: ItemDelegate {
            required property var modelData
            width: ListView.view.width
            text: modelData.key + "  ·  " + (100 * modelData.x).toFixed(0) + "% / " + (100 * modelData.y).toFixed(0) + "%"
            onClicked: root.removeRequested(modelData.key)
            ToolTip.text: "Quitar asignación"
            ToolTip.visible: hovered
        }
    }
}
