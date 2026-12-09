// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property string text: "PC-01"
    property color statusColor: (Theme).accent
    property bool hasDot: true
    property real cutSize: (Theme).cutXs
    property real maxTextWidth: 260.0
    implicitHeight: 24.0
    implicitWidth: (Math).min(((layout).implicitWidth + ((Spacing).sm * 2)), (root).maxTextWidth)
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (root).cutSize
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: (Theme).surfaceElevated
        borderColor: (Theme).controlBorder
        borderWidth: 1.0
    }
    RowLayout {
        id: layout
        anchors {
            verticalCenter: (parent).verticalCenter
            left: (parent).left
            right: (parent).right
            leftMargin: (Spacing).sm
            rightMargin: (Spacing).sm
        }
        spacing: 6.0
        Rectangle {
            visible: (root).hasDot
            implicitWidth: 6.0
            implicitHeight: 6.0
            Layout.preferredWidth: 6.0
            Layout.preferredHeight: 6.0
            Layout.alignment: (Qt).AlignVCenter
            color: (root).statusColor
        }
        Text {
            Layout.fillWidth: true
            Layout.minimumWidth: 0.0
            Layout.alignment: (Qt).AlignVCenter
            text: (root).text
            font {
                family: (Typography).fontFamily
                pixelSize: (Typography).sizeMicro
                weight: (Typography).weightSemiBold
            }
            color: (Theme).textPrimary
            elide: (Text).ElideRight
            wrapMode: (Text).NoWrap
            renderType: (Text).QtRendering
        }
    }
}
