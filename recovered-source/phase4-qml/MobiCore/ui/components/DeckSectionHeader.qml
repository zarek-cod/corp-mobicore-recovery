// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

RowLayout {
    id: root
    property string iconName: ""
    property string titleText: ""
    property string metaText: ""
    property color metaColor: (Theme).textMuted
    property string platformOnly: ""
    readonly property bool platformLocked: ((((root).platformOnly).length > 0) && (platformTag).locked)
    Layout.fillWidth: true
    spacing: 12.0
    Text {
        text: (root).titleText
        font {
            family: (Typography).fontFamilyLabel
            pixelSize: 12.0
            weight: (Font).DemiBold
            letterSpacing: (Typography).trackingEyebrow
            capitalization: (Font).AllUppercase
        }
        color: (Theme).textSecondary
        Layout.minimumWidth: implicitWidth
        Layout.alignment: (Qt).AlignVCenter
        renderType: (Text).QtRendering
    }
    Rectangle {
        Layout.fillWidth: true
        Layout.minimumWidth: 16.0
        Layout.preferredHeight: 1.0
        Layout.alignment: (Qt).AlignVCenter
        color: (Theme).divider
    }
    Text {
        visible: (((root).metaText).length > 0)
        text: (root).metaText
        font {
            family: (Typography).fontFamily
            pixelSize: 12.0
        }
        color: (root).metaColor
        elide: (Text).ElideRight
        Layout.preferredWidth: implicitWidth
        Layout.minimumWidth: 0.0
        Layout.alignment: (Qt).AlignVCenter
        renderType: (Text).QtRendering
    }
    PlatformOnlyTag {
        id: platformTag
        platform: ((((root).platformOnly).length > 0) ? (root).platformOnly : "android")
        visible: ((((root).platformOnly).length > 0) && locked)
    }
}
