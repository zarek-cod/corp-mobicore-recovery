// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property string text: "PRO"
    property bool isPro: true
    property bool solid: false
    property bool showCrown: true
    property real badgeHeight: 20.0
    property color accentColor: (Theme).accent
    property color secondaryTextColor: (Theme).textSecondary
    property real cutSize: (Theme).cutXs
    property bool interactive: false
    signal clicked()
    readonly property bool hovered: ((badgeMouse).containsMouse && (root).interactive)
    readonly property bool crownVisible: ((root).isPro && (root).showCrown)
    readonly property int crownSize: (Math).round(((root).badgeHeight * 0.66))
    readonly property int padX: (((root).badgeHeight <= 18) ? 6 : 8)
    readonly property color inkColor: ((!(root).isPro) ? (root).secondaryTextColor : ((root).solid ? (Theme).textOnAccent : (root).accentColor))
    implicitHeight: badgeHeight
    implicitWidth: (Math).max((badgeHeight * 1.8), ((content).implicitWidth + ((root).padX * 2)))
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (root).cutSize
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: ((!(root).isPro) ? ((root).hovered ? (Theme).surfaceHover : (Theme).surfaceElevated) : ((root).solid ? ((root).hovered ? "#D4FF66" : (root).accentColor) : ((root).hovered ? "#1A2410" : "#10160A")))
        borderColor: ((!(root).isPro) ? ((root).hovered ? (Theme).controlBorderHover : (Theme).controlBorder) : ((root).solid ? ((root).hovered ? "#D4FF66" : (root).accentColor) : ((root).hovered ? (root).accentColor : "#7FA52A")))
        borderWidth: 1.0
    }
    Row {
        id: content
        anchors {
            centerIn: parent
        }
        spacing: (((root).badgeHeight <= 18) ? 3 : 4)
        CrispIcon {
            visible: (root).crownVisible
            name: "crown"
            size: (root).crownSize
            color: (root).inkColor
            anchors {
                verticalCenter: (parent).verticalCenter
                verticalCenterOffset: -0.5
            }
        }
        Text {
            id: label
            text: (root).text
            font {
                family: (Typography).fontFamilyLabel
                pixelSize: (((root).badgeHeight <= 18) ? 10 : 11)
                weight: (Typography).weightBold
                letterSpacing: 1.0
            }
            color: (root).inkColor
            anchors {
                verticalCenter: (parent).verticalCenter
            }
            renderType: (Text).QtRendering
        }
    }
    MouseArea {
        id: badgeMouse
        anchors {
            fill: parent
        }
        enabled: (root).interactive
        hoverEnabled: (root).interactive
        cursorShape: ((root).interactive ? (Qt).PointingHandCursor : (Qt).ArrowCursor)
        onClicked: { (root).clicked() }
    }
}
