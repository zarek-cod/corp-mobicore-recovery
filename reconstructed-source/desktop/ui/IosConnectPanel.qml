import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Frame {
    background: Rectangle { color: Theme.surface; radius: 12; border.color: Theme.line }
    ColumnLayout {
        anchors.fill: parent
        spacing: 14
        Label { text: "iPhone y iPad"; font.pixelSize: 24; color: Theme.text }
        Label {
            text: "Conecta por USB. Confirma la confianza desde el dispositivo si iOS la solicita."
            color: Theme.muted; wrapMode: Text.WordWrap; Layout.fillWidth: true
        }
        Button { text: "Consultar usbmux"; onClicked: devices.scanIos() }
        Label { text: devices.iosStatus; color: Theme.muted; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        ListView {
            Layout.fillWidth: true; Layout.fillHeight: true; clip: true
            model: devices.iosDevices
            delegate: ItemDelegate {
                required property var modelData
                width: ListView.view.width
                text: modelData.label + "  ·  " + modelData.transport
            }
        }
        Label {
            text: "Disponible en esta compilación: inventario USB local."
            color: Theme.muted; Layout.fillWidth: true; wrapMode: Text.WordWrap
        }
    }
}
