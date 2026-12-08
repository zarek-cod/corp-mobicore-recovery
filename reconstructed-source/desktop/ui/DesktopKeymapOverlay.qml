import QtQuick
import QtQuick.Controls

FocusScope {
    id: root
    property var bindings: []
    property bool editing: false
    signal pointChosen(real x, real y)
    signal keyTriggered(var binding)
    activeFocusOnTab: true
    Rectangle {
        anchors.fill: parent
        border.color: root.activeFocus ? Theme.accent : Theme.line
        radius: 7
        color: Theme.raised
    }
    Label {
        anchors.centerIn: parent; visible: root.bindings.length === 0
        text: root.editing ? "Haz clic en el área para fijar un punto" : "Selecciona un perfil con mapeos"
        color: Theme.muted
    }
    Repeater {
        model: root.bindings
        delegate: Rectangle {
            required property var modelData
            width: 36; height: 36; radius: 18
            x: (root.width - width) * modelData.x
            y: (root.height - height) * modelData.y
            color: Theme.background; border.color: Theme.accent
            Label { anchors.centerIn: parent; text: modelData.key; color: Theme.accent }
        }
    }
    MouseArea {
        anchors.fill: parent
        onClicked: mouse => {
            root.forceActiveFocus()
            if (root.editing && width > 0 && height > 0) root.pointChosen(mouse.x / width, mouse.y / height)
        }
    }
    Keys.onPressed: event => {
        if (root.editing || event.isAutoRepeat || event.modifiers !== Qt.NoModifier) return
        let key = event.text.toUpperCase()
        for (let binding of root.bindings) {
            if (binding.key === key) {
                event.accepted = true
                root.keyTriggered(binding)
                return
            }
        }
    }
}
