// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

CutFrame {
    id: root
    property int stepNumber: 1.0
    property string title: ""
    property string description: ""
    property int stateIndex: 0.0
    property bool isLast: false
    property string statusText: ""
    implicitWidth: 480.0
    implicitHeight: ((rowContent).implicitHeight + 24)
    cutSize: (Theme).cutMd
    cutTopLeft: true
    cutBottomRight: true
    fillColor: { if (((root).stateIndex === 3)) return "#16101A"; if (((root).stateIndex === 1)) return (Theme).optionTileBgSelected; return (Theme).optionTileBg }
    borderColor: { if (((root).stateIndex === 3)) return (Theme).errorBorder; if (((root).stateIndex === 1)) return (Theme).accent; if (((root).stateIndex === 2)) return (Theme).controlBorder; return (Theme).optionTileBorder }
    borderWidth: 1.0
    showCyberRail: ((root).stateIndex === 1)
    cyberRailColor: (Theme).accent
    RowLayout {
        id: rowContent
        anchors {
            fill: parent
            leftMargin: 16.0
            rightMargin: 16.0
            topMargin: 12.0
            bottomMargin: 12.0
        }
        spacing: 16.0
        CutFrame {
            id: badgeFrame
            Layout.preferredWidth: 32.0
            Layout.preferredHeight: 32.0
            Layout.alignment: (Qt).AlignVCenter
            cutSize: (Theme).cutXs
            cutTopLeft: true
            cutBottomRight: true
            fillColor: (((root).stateIndex === 1) ? (Theme).optionTileBgSelected : (Theme).optionTileBg)
            borderColor: { if (((root).stateIndex === 3)) return (Theme).error; if (((root).stateIndex >= 1)) return (Theme).accent; return (Theme).controlBorder }
            borderWidth: 1.0
            CrispIcon {
                visible: ((root).stateIndex === 2)
                anchors {
                    centerIn: parent
                }
                name: "check"
                size: 14.0
                color: (Theme).accent
            }
            CrispIcon {
                visible: ((root).stateIndex === 3)
                anchors {
                    centerIn: parent
                }
                name: "close"
                size: 13.0
                color: (Theme).error
            }
            Text {
                visible: ((root).stateIndex < 2)
                anchors {
                    centerIn: parent
                }
                text: ("0" + ((root).stepNumber).toString())
                font {
                    family: (Typography).monoFontFamily
                    pixelSize: 12.0
                    weight: (Font).Medium
                }
                color: (((root).stateIndex === 1) ? (Theme).accent : (Theme).textMuted)
                renderType: (Text).QtRendering
            }
        }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.alignment: (Qt).AlignVCenter
            spacing: 3.0
            Text {
                Layout.fillWidth: true
                text: (root).title
                font {
                    family: (Typography).fontFamily
                    pixelSize: 14.0
                    weight: (Typography).weightSemiBold
                }
                color: (((root).stateIndex === 1) ? "#FFFFFF" : (((root).stateIndex >= 2) ? (Theme).textBody : (Theme).textSoft))
                elide: (Text).ElideRight
                renderType: (Text).QtRendering
            }
            Text {
                Layout.fillWidth: true
                text: (root).description
                font {
                    family: (Typography).fontFamily
                    pixelSize: 12.0
                }
                color: (((root).stateIndex === 1) ? (Theme).textSoft : (Theme).textMuted)
                wrapMode: (Text).WordWrap
                renderType: (Text).QtRendering
            }
        }
    }
}
