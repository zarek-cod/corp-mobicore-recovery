import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Frame {
    id: root
    signal profileSelected(var profile)
    property var currentProfile: null
    function selectProfile(profile) {
        currentProfile = profile
        editor.openProfile(profile)
        profileSelected(profile)
    }
    background: Rectangle { color: Theme.surface; radius: 12; border.color: Theme.line }
    RowLayout {
        anchors.fill: parent; spacing: 16
        ColumnLayout {
            Layout.preferredWidth: 220; Layout.fillHeight: true
            Label { text: "Biblioteca"; font.pixelSize: 23 }
            Button {
                text: "Nuevo perfil"
                onClicked: root.selectProfile(null)
            }
            ListView {
                Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                model: profileStore.profiles
                delegate: ItemDelegate {
                    required property var modelData
                    width: ListView.view.width
                    text: modelData.name
                    highlighted: root.currentProfile && root.currentProfile.id === modelData.id
                    onClicked: root.selectProfile(modelData)
                }
            }
            Button {
                text: "Eliminar perfil"
                enabled: root.currentProfile !== null
                onClicked: removeDialog.open()
            }
        }
        IosKeymapEditor {
            id: editor
            Layout.fillWidth: true; Layout.fillHeight: true
            onProfileSaved: savedId => {
                for (const profile of profileStore.profiles) {
                    if (profile.id === savedId) { root.selectProfile(profile); return }
                }
            }
        }
    }
    Dialog {
        id: removeDialog
        anchors.centerIn: parent
        title: "¿Eliminar el perfil local?"
        standardButtons: Dialog.Ok | Dialog.Cancel
        onAccepted: {
            if (root.currentProfile && profileStore.removeProfile(root.currentProfile.id)) root.selectProfile(null)
        }
    }
}
