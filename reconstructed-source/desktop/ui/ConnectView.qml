import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

RowLayout {
    id: root
    spacing: 16
    signal serialSelected(string serial)
    Frame {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 480
        background: Rectangle { color: Theme.surface; radius: 12; border.color: Theme.line }
        ColumnLayout {
            anchors.fill: parent
            spacing: 14
            Label { text: "Android"; font.pixelSize: 24; color: Theme.text }
            Label {
                text: "ADB detecta dispositivos por USB o con una conexión inalámbrica ya autorizada."
                color: Theme.muted; wrapMode: Text.WordWrap; Layout.fillWidth: true
            }
            Button { text: "Buscar con ADB"; onClicked: devices.scanAndroid() }
            Label { text: devices.androidStatus; color: Theme.muted; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            ListView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                model: devices.androidDevices
                delegate: ItemDelegate {
                    required property var modelData
                    required property int index
                    width: ListView.view.width
                    text: modelData.serial + "  ·  " + modelData.state
                    enabled: modelData.state === "device"
                    highlighted: ListView.isCurrentItem
                    onClicked: {
                        ListView.view.currentIndex = index
                        root.serialSelected(modelData.serial)
                    }
                }
            }
            Connections {
                target: devices
                function onAndroidDevicesChanged() { root.serialSelected("") }
            }
        }
    }
    IosConnectPanel { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 480 }
}
