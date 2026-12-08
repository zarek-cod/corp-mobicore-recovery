import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: window
    width: 1060
    height: 760
    minimumWidth: 820
    minimumHeight: 660
    visible: true
    title: "Corp. MobiCore — recuperación"
    color: Theme.background
    palette.window: Theme.background
    palette.base: Theme.background
    palette.button: Theme.raised
    palette.mid: Theme.line
    palette.text: Theme.text
    palette.windowText: Theme.text
    palette.buttonText: Theme.text
    palette.highlight: Theme.accent
    palette.highlightedText: Theme.background
    property string selectedSerial: ""
    property var selectedProfile: null

    header: Rectangle {
        implicitHeight: 72
        color: Theme.surface
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 26
            anchors.rightMargin: 26
            spacing: 20
            Image {
                source: "qrc:/mobicore/assets/wordmark_transparent.png"
                fillMode: Image.PreserveAspectFit
                Layout.preferredWidth: 212
                Layout.preferredHeight: 46
                Accessible.name: "Corp. MobiCore"
            }
            Label { text: "Compilación de desarrollo"; color: Theme.muted; Layout.fillWidth: true }
            Button { text: "Ajustes"; enabled: devAccess.granted; onClicked: settings.open() }
        }
    }
    SettingsModal { id: settings; parent: Overlay.overlay; anchors.centerIn: parent }

    ProAccessGateView {
        anchors.centerIn: parent
        width: Math.min(parent.width - 52, 590)
        visible: !devAccess.granted
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 14
        visible: devAccess.granted
        TabBar {
            id: tabs
            Layout.fillWidth: true
            TabButton { text: "Conexión" }
            TabButton { text: "Transmisión" }
            TabButton { text: "Perfiles" }
        }
        StackLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            currentIndex: tabs.currentIndex
            ConnectView { onSerialSelected: serial => window.selectedSerial = serial }
            VideoView { serial: window.selectedSerial; profile: window.selectedProfile }
            ProfileLibrary { onProfileSelected: profile => window.selectedProfile = profile }
        }
    }
}
