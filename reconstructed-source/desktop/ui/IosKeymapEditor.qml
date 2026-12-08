import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: editor
    property string profileId: ""
    property var bindings: []
    signal profileSaved(string id)
    function openProfile(profile) {
        profileId = profile ? profile.id : ""
        profileName.text = profile ? profile.name : ""
        displayWidth.value = profile ? profile.width : 1080
        displayHeight.value = profile ? profile.height : 1920
        bindings = profile ? profile.bindings : []
    }
    RowLayout {
        Layout.fillWidth: true
        TextField { id: profileName; placeholderText: "Nombre del perfil"; maximumLength: 72; Layout.fillWidth: true }
        Label { text: "Ancho" }
        SpinBox { id: displayWidth; from: 1; to: 16384; value: 1080; editable: true }
        Label { text: "Alto" }
        SpinBox { id: displayHeight; from: 1; to: 16384; value: 1920; editable: true }
    }
    RowLayout {
        Layout.fillWidth: true
        TextField { id: keyInput; maximumLength: 1; placeholderText: "Tecla"; Layout.preferredWidth: 72 }
        Label { text: "Escribe A–Z o 0–9 y luego haz clic en el mapa."; color: Theme.muted; Layout.fillWidth: true; wrapMode: Text.WordWrap }
    }
    RowLayout {
        Layout.fillWidth: true; Layout.fillHeight: true
        DesktopKeymapOverlay {
            Layout.fillWidth: true; Layout.fillHeight: true
            editing: true; bindings: editor.bindings
            onPointChosen: (x, y) => {
                const key = keyInput.text.toUpperCase()
                if (!/^[A-Z0-9]$/.test(key)) return
                editor.bindings = editor.bindings.filter(item => item.key !== key).concat([{key: key, x: x, y: y}])
                keyInput.clear()
            }
        }
        KeymapInspector {
            Layout.preferredWidth: 150; Layout.fillHeight: true
            bindings: editor.bindings
            onRemoveRequested: key => editor.bindings = editor.bindings.filter(item => item.key !== key)
        }
    }
    RowLayout {
        Label { text: profileStore.status; color: Theme.muted; Layout.fillWidth: true; wrapMode: Text.WordWrap }
        Button {
            text: "Guardar perfil"
            enabled: profileName.text.trim().length > 0
            onClicked: {
                const savedId = profileStore.saveProfile({id: editor.profileId, name: profileName.text,
                                                          width: displayWidth.value, height: displayHeight.value,
                                                          bindings: editor.bindings})
                if (savedId) editor.profileSaved(savedId)
            }
        }
    }
}
