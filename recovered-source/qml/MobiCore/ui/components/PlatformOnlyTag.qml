// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property string platform: "android"
    property real badgeHeight: 18.0
    readonly property string activePlatform: ((((typeof appController) !== "undefined") && (appController && (appController).devices)) ? ((appController).devices).activePlatform : "android")
    readonly property bool locked: (((root).platform === "ios") ? ((root).activePlatform !== "ios") : ((root).activePlatform === "ios"))
    readonly property bool en: ((((typeof appController) !== "undefined") && appController) ? ((appController).currentLanguage === 1) : false)
    visible: (root).locked
    implicitHeight: (root).badgeHeight
    implicitWidth: (((label).implicitWidth + (icon).width) + 18)
    Layout.alignment: (Qt).AlignVCenter
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (Theme).cutXs
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: "#241A08"
        borderColor: "#E0A23A"
        borderWidth: 1.0
    }
    Row {
        anchors {
            centerIn: parent
        }
        spacing: 4.0
        CrispIcon {
            id: icon
            name: "phone"
            size: (Math).round(((root).badgeHeight * 0.62))
            color: "#FFC15A"
            anchors {
                verticalCenter: (parent).verticalCenter
            }
        }
        Text {
            id: label
            anchors {
                verticalCenter: (parent).verticalCenter
            }
            text: root.platform === "ios" ? I18n.t((typeof appController !== "undefined" && appController ? appController.currentLanguage : 0), "Chỉ iPhone", "iPhone only") : I18n.t((typeof appController !== "undefined" && appController ? appController.currentLanguage : 0), "Chỉ Android", "Android only")
            font {
                family: (Typography).fontFamilyLabel
                pixelSize: (((root).badgeHeight <= 18) ? 10 : 11)
                weight: (Font).DemiBold
                letterSpacing: 0.4
            }
            color: "#FFC15A"
            renderType: (Text).QtRendering
        }
    }
}
