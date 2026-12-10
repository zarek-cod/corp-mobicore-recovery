// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    objectName: "deviceChooserDialog"
    readonly property var router: ((appController).devices ? (appController).devices : null)
    readonly property bool en: ((appController).currentLanguage === 1)
    readonly property var iphone: (((root).router && (((root).router).ios && ((((root).router).ios).deviceCount > 0))) ? (((root).router).ios).primary : ({}))
    property string androidName: ""
    visible: ((root).router ? ((root).router).chooserVisible : false)
    z: 50.0
    Rectangle {
        anchors {
            fill: parent
        }
        color: "#CC05070A"
        MouseArea {
            anchors {
                fill: parent
            }
            hoverEnabled: true
            acceptedButtons: (Qt).AllButtons
        }
    }
    CutFrame {
        anchors {
            centerIn: parent
        }
        width: (Math).min(((parent).width - 48), 560)
        implicitHeight: ((chooserCol).implicitHeight + 48)
        height: implicitHeight
        cutSize: 12.0
        cutTopLeft: true
        cutBottomRight: true
        fillColor: (Theme).panel
        borderColor: (Theme).panelBorder
        borderWidth: 1.0
        ColumnLayout {
            id: chooserCol
            anchors {
                left: (parent).left
                right: (parent).right
                top: (parent).top
                margins: 24.0
            }
            spacing: 14.0
            DeckSectionHeader {
                iconName: "phone"
                titleText: (I18n).t((appController).currentLanguage, "ĐANG CẮM 2 ĐIỆN THOẠI", "TWO PHONES PLUGGED IN")
            }
            Text {
                Layout.fillWidth: true
                text: (I18n).t((appController).currentLanguage, "Chọn máy bạn muốn chơi. MobiCore giữ lựa chọn này cho tới khi rút một máy ra.", "Pick the phone you want to play on. MobiCore keeps this choice until one phone is unplugged.")
                font {
                    family: (Typography).fontFamily
                    pixelSize: 13.0
                }
                color: (Theme).textSecondary
                wrapMode: (Text).WordWrap
                renderType: (Text).QtRendering
            }
            RowLayout {
                Layout.fillWidth: true
                spacing: 12.0
                GamingOptionTile {
                    objectName: "chooseAndroid"
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1.0
                    implicitHeight: 72.0
                    title: "Android"
                    subtitle: ((((root).androidName).length > 0) ? (root).androidName : (I18n).t((appController).currentLanguage, "Điện thoại Android", "Android phone"))
                    onClicked: { if ((root).router) { ((root).router).choosePlatform("android") } }
                }
                GamingOptionTile {
                    objectName: "chooseIos"
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1.0
                    implicitHeight: 72.0
                    title: "iPhone"
                    subtitle: [(((root).iphone).model || "iPhone"), (((root).iphone).iosVersion ? ("iOS " + ((root).iphone).iosVersion) : "")].filter(function(s) { return ((s).length > 0) }).join(" · ")
                    onClicked: { if ((root).router) { ((root).router).choosePlatform("ios") } }
                }
            }
        }
    }
}
