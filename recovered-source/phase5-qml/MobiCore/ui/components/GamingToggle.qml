// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Controls.Basic
import "../design"

Switch {
    id: control
    implicitWidth: 44.0
    implicitHeight: 22.0
    hoverEnabled: true
    leftPadding: 0.0
    rightPadding: 0.0
    topPadding: 0.0
    bottomPadding: 0.0
    indicator: Item {
        implicitWidth: 44.0
        implicitHeight: 22.0
        width: 44.0
        height: 22.0
        opacity: ((control).enabled ? 1 : (Theme).opacityDisabled)
        CutFrame {
            id: track
            anchors {
                fill: parent
            }
            cutSize: (Theme).cutXs
            cutTopLeft: true
            cutBottomRight: true
            cutTopRight: false
            cutBottomLeft: false
            fillColor: ((control).checked ? ((control).down ? (Theme).accentPressed : ((control).hovered ? (Theme).accentHover : (Theme).accent)) : ((control).hovered ? (Theme).surfaceHover : (Theme).surfaceElevated))
            borderColor: ((control).checked ? fillColor : ((control).hovered ? (Theme).controlBorderHover : (Theme).controlBorder))
            borderWidth: 1.0
        }
        CutFrame {
            id: thumb
            width: 16.0
            height: 16.0
            cutSize: (Theme).cutXs
            cutTopLeft: true
            cutBottomRight: true
            cutTopRight: false
            cutBottomLeft: false
            anchors {
                verticalCenter: (parent).verticalCenter
            }
            x: ((control).checked ? (((parent).width - width) - 3) : 3)
            fillColor: ((control).checked ? (Theme).textOnAccent : (((control).hovered || (control).down) ? (Theme).textSecondary : (Theme).textMuted))
            borderColor: "transparent"
            borderWidth: 0.0
            Behavior on x {
                NumberAnimation {
                    duration: 120.0
                    easing {
                        type: (Easing).OutCubic
                    }
                }
            }
        }
    }
    MouseArea {
        anchors {
            fill: parent
        }
        cursorShape: (Qt).PointingHandCursor
        onClicked: { (control).toggle(); (control).toggled() }
    }
}
