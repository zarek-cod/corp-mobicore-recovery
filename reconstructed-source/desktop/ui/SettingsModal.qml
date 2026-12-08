import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Dialog {
    id: modal
    title: "Rutas de herramientas"
    modal: true
    width: Math.min(640, parent.width - 48)
    standardButtons: Dialog.Save | Dialog.Cancel
    onOpened: { adb.text = devices.adbPath; scrcpy.text = devices.scrcpyPath; python.text = devices.iosPython }
    onAccepted: devices.configureTools(adb.text, scrcpy.text, python.text)
    ColumnLayout {
        anchors.fill: parent
        Label { text: "ADB" }
        TextField { id: adb; placeholderText: "Ruta absoluta de adb.exe"; Layout.fillWidth: true }
        Label { text: "scrcpy 4.1" }
        TextField { id: scrcpy; placeholderText: "Ruta absoluta de scrcpy.exe"; Layout.fillWidth: true }
        Label { text: "Python para usbmux" }
        TextField { id: python; placeholderText: "Ruta de python.exe con pymobiledevice3"; Layout.fillWidth: true }
    }
}
