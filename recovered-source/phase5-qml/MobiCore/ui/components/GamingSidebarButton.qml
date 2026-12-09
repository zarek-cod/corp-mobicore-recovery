// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property string label: ""
    property string iconType: ""
    property bool active: false
    signal clicked()
    ToolTip.visible: ((mouseArea).containsMouse && (labelText).truncated)
    ToolTip.text: (root).label
    ToolTip.delay: 450.0
    implicitHeight: 40.0
    implicitWidth: 204.0
    CutFrame {
        id: bgRect
        anchors {
            fill: parent
        }
        cutSize: (Theme).cutSm
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: ((root).active ? (Theme).surfaceElevated : ((mouseArea).containsMouse ? "#121518" : "transparent"))
        borderColor: ((root).active ? (Theme).controlBorder : "transparent")
        borderWidth: 1.0
        litCut: (root).active
    }
    MouseArea {
        id: mouseArea
        anchors {
            fill: parent
        }
        hoverEnabled: true
        cursorShape: (Qt).PointingHandCursor
        onClicked: { (root).clicked() }
    }
    RowLayout {
        anchors {
            fill: parent
            leftMargin: 12.0
            rightMargin: 12.0
        }
        spacing: 12.0
        CrispIcon {
            Layout.alignment: (Qt).AlignVCenter
            size: 16.0
            name: (root).iconType
            color: ((root).active ? (Theme).accent : ((mouseArea).containsMouse ? (Theme).textSoft : (Theme).textMuted))
        }
        Text {
            id: labelText
            Layout.fillWidth: true
            text: (root).label
            font {
                family: (Typography).fontFamily
                pixelSize: (Typography).sizeSmall
                weight: ((root).active ? (Typography).weightSemiBold : (Typography).weightMedium)
            }
            color: ((root).active ? (Theme).textPrimary : ((mouseArea).containsMouse ? (Theme).textBody : (Theme).textSecondary))
            elide: (Text).ElideRight
            clip: true
            renderType: (Text).QtRendering
        }
    }
}
