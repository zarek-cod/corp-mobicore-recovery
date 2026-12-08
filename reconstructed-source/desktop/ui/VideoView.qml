import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Frame {
    id: view
    property string serial: ""
    property var profile: null
    background: Rectangle { color: Theme.surface; radius: 12; border.color: Theme.line }
    ColumnLayout {
        anchors.fill: parent
        spacing: 14
        Label { text: "Transmisión Android"; font.pixelSize: 25; color: Theme.text }
        Label { text: view.serial || "Selecciona un Android autorizado en Conexión."; color: Theme.muted }
        Label { text: devices.androidStatus; color: Theme.muted; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        RowLayout {
            Label { text: "Límite de resolución" }
            SpinBox { id: maxSize; from: 256; to: 4096; value: 1600; stepSize: 128; editable: true }
            CheckBox { id: audio; text: "Audio"; checked: true }
            Item { Layout.fillWidth: true }
            Button {
                text: "Abrir scrcpy"; enabled: view.serial.length > 0 && !devices.streaming
                onClicked: devices.startAndroid(view.serial, audio.checked, maxSize.value)
            }
            Button { text: "Detener"; enabled: devices.streaming; onClicked: devices.stopAndroid() }
        }
        Rectangle {
            Layout.fillWidth: true; Layout.fillHeight: true
            radius: 8; border.color: Theme.line; color: Theme.background
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 16; spacing: 10
                Label { text: view.profile ? view.profile.name : "Sin perfil seleccionado"; font.pixelSize: 17 }
                Label {
                    Layout.fillWidth: true; color: Theme.muted; wrapMode: Text.WordWrap
                    text: "scrcpy muestra el vídeo en su ventana. Haz clic aquí para usar los mapeos del perfil en MobiCore."
                }
                DesktopKeymapOverlay {
                    id: overlay
                    Layout.fillWidth: true; Layout.fillHeight: true
                    bindings: view.profile ? view.profile.bindings : []
                    enabled: devices.streaming && view.profile !== null && view.serial.length > 0
                    onKeyTriggered: binding => devices.tap(view.serial,
                        Math.round(binding.x * (view.profile.width - 1)), Math.round(binding.y * (view.profile.height - 1)))
                }
            }
        }
    }
}
