import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

Frame {
    id: panel
    padding: 24
    background: Rectangle { color: Theme.surface; radius: 12; border.color: Theme.line }
    ColumnLayout {
        width: parent.width
        spacing: 12
        Label { text: "Acceso de desarrollo"; font.pixelSize: 27 }
        Label { text: devAccess.message; color: Theme.muted; Layout.fillWidth: true; wrapMode: Text.WordWrap }
        Button { text: "Copiar identificador del equipo"; enabled: devAccess.deviceId.length > 0; onClicked: devAccess.copyDeviceId() }
        Label { text: "Certificado de desarrollo" }
        RowLayout {
            TextField { id: certificate; text: devAccess.certPath; Layout.fillWidth: true }
            Button { text: "Elegir archivo"; onClicked: certDialog.open() }
        }
        Label { text: "Clave pública de la autoridad de desarrollo" }
        RowLayout {
            TextField { id: publicKey; text: devAccess.trustPath; Layout.fillWidth: true }
            Button { text: "Elegir archivo"; onClicked: keyDialog.open() }
        }
        Button {
            text: "Verificar certificado"
            enabled: certificate.text.length > 0 && publicKey.text.length > 0
            onClicked: devAccess.activate(certificate.text, publicKey.text)
        }
    }
    FileDialog {
        id: certDialog
        nameFilters: ["Certificados de desarrollo (*.devlic)", "Todos los archivos (*)"]
        onAccepted: certificate.text = decodeURIComponent(selectedFile.toString().replace(/^file:\/\/\/(?=[A-Za-z]:)/, ""))
    }
    FileDialog {
        id: keyDialog
        nameFilters: ["Claves públicas (*.ed25519)", "Todos los archivos (*)"]
        onAccepted: publicKey.text = decodeURIComponent(selectedFile.toString().replace(/^file:\/\/\/(?=[A-Za-z]:)/, ""))
    }
}
