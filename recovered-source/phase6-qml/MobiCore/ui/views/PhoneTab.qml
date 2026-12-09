// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Basic
import QtQuick.Layouts
import "../design"
import "../components"

ScrollView {
    id: root
    readonly property bool en: ((appController).currentLanguage === 1)
    readonly property bool isIos: (Boolean((appController).devices) && (((appController).devices).activePlatform === "ios"))
    contentWidth: availableWidth
    contentHeight: ((phoneCol).implicitHeight + ((Spacing).lg * 2))
    clip: true
    Component.onCompleted: { if ((root).contentItem && ("boundsBehavior" in (root).contentItem)) { root.contentItem.boundsBehavior = (Flickable).StopAtBounds; root.contentItem.flickDeceleration = 3200; root.contentItem.maximumFlickVelocity = 2600 } }
    ScrollBar.vertical: ScrollBar {
        policy: (ScrollBar).AsNeeded
        width: 6.0
        background: Rectangle {
            implicitWidth: 6.0
            color: "transparent"
        }
        contentItem: Rectangle {
            implicitWidth: 4.0
            color: ((parent).pressed ? (Theme).accent : ((parent).hovered ? (Theme).controlBorderHover : (Theme).controlBorder))
        }
    }
    component IosBlock: ColumnLayout {
        property bool slotActive: false
        Layout.fillWidth: true
        visible: slotActive
        spacing: 12.0
        DeckSectionHeader {
            Layout.fillWidth: true
            iconName: "phone"
            titleText: "IPHONE"
            platformOnly: "ios"
        }
        Loader {
            objectName: "iphoneSectionLoader"
            Layout.fillWidth: true
            Layout.preferredHeight: (item ? (item).implicitHeight : 0)
            active: (parent).slotActive
            enabled: (root).isIos
            opacity: ((root).isIos ? 1 : 0.6)
            source: "PhoneIosSection.qml"
        }
    }
    ColumnLayout {
        id: phoneCol
        width: (root).availableWidth
        spacing: 32.0
        FeatureIssues {
            objectName: "phoneIssues"
            Layout.fillWidth: true
            surface: "phone"
            includeSettings: true
        }
        IosBlock {
            slotActive: (root).isIos
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 12.0
            DeckSectionHeader {
                Layout.fillWidth: true
                visible: (root).isIos
                iconName: "phone"
                titleText: (I18n).t((appController).currentLanguage, "ĐIỆN THOẠI ANDROID", "ANDROID PHONE")
                platformOnly: "android"
            }
            Loader {
                id: androidSectionLoader
                Layout.fillWidth: true
                Layout.preferredHeight: (visible ? (item ? (item).implicitHeight : -1) : 0)
                asynchronous: false
                objectName: "androidSectionLoader"
                active: true
                enabled: (!(root).isIos)
                opacity: ((root).isIos ? 0.6 : 1)
                property bool loadedOnce: false
                visible: (status === (Loader).Ready)
                source: "PhoneAndroidSection.qml"
                onStatusChanged: { if (status === Loader.Ready) { Qt.callLater(function() { if (status === Loader.Ready) loadedOnce = true }) } }
            }
        }
        IosBlock {
            slotActive: (!(root).isIos)
        }
    }
}
