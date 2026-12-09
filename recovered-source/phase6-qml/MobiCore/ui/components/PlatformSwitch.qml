// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

SegmentedTrack {
    id: root
    objectName: "platformSwitch"
    readonly property var router: ((((typeof appController) !== "undefined") && (appController).devices) ? (appController).devices : null)
    readonly property string current: (router ? (router).activePlatform : "android")
    readonly property bool locked: (router ? (router).platformLocked : false)
    readonly property bool en: ((appController).currentLanguage === 1)
    implicitHeight: 40.0
    Layout.fillWidth: true
    GamingOptionTile {
        objectName: "platformAndroid"
        Layout.fillWidth: true
        Layout.preferredWidth: 1.0
        segment: true
        title: "Android"
        selected: ((root).current === "android")
        enabled: ((!(root).locked) || ((root).current === "android"))
        tooltipText: (((root).locked && ((root).current !== "android")) ? (I18n).t((appController).currentLanguage, "Đang cắm iPhone", "An iPhone is plugged in") : "")
        onClicked: { if ((root).router && (!(root).locked)) { root.router.guidePlatform = "android" } }
    }
    GamingOptionTile {
        objectName: "platformIos"
        Layout.fillWidth: true
        Layout.preferredWidth: 1.0
        segment: true
        title: "iPhone"
        selected: ((root).current === "ios")
        enabled: ((!(root).locked) || ((root).current === "ios"))
        tooltipText: (((root).locked && ((root).current !== "ios")) ? (I18n).t((appController).currentLanguage, "Đang cắm máy Android", "An Android phone is plugged in") : "")
        onClicked: { if ((root).router && (!(root).locked)) { root.router.guidePlatform = "ios" } }
    }
}
