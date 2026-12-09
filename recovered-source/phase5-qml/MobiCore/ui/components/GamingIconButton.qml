// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Shapes
import "../design"

Button {
    id: control
    property string iconSymbol: "settings"
    property alias iconName: control.iconSymbol
    property real iconSize: 16.0
    property color customFg: "transparent"
    property string tooltipText: ""
    implicitWidth: 32.0
    implicitHeight: 32.0
    hoverEnabled: true
    ToolTip.visible: ((control).hovered && (((control).tooltipText).length > 0))
    ToolTip.text: (control).tooltipText
    ToolTip.delay: 450.0
    background: CutFrame {
        cutSize: (Theme).cutSm
        fillColor: { if ((control).down) return (Theme).surfacePressed; if ((control).hovered) return (Theme).surfaceHover; return "transparent" }
        borderColor: ((control).activeFocus ? (Theme).accentHover : ((control).hovered ? (Theme).controlBorder : "transparent"))
        borderWidth: 1.0
    }
    contentItem: Item {
        id: iconContent
        readonly property color resolvedColor: { if ((((control).customFg).a > 0)) return (control).customFg; if ((((control).iconSymbol === "close") && (control).hovered)) return (Theme).errorText; if ((control).hovered) return (Theme).textPrimary; return (Theme).textSecondary }
        Shape {
            visible: ((control).iconSymbol === "settings")
            anchors {
                centerIn: parent
            }
            width: 24.0
            height: 24.0
            scale: ((control).iconSize / 24)
            preferredRendererType: (Shape).CurveRenderer
            antialiasing: true
            ShapePath {
                strokeWidth: 0.0
                fillColor: (iconContent).resolvedColor
                PathSvg {
                    path: "M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.07-.94l2.03-1.58a.49.49 0 0 0 .12-.61l-1.92-3.32a.488.488 0 0 0-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54a.484.484 0 0 0-.48-.41h-3.84c-.24 0-.43.17-.47.41l-.36 2.54c-.59.24-1.13.57-1.62.94l-2.39-.96c-.22-.08-.47 0-.59.22L2.74 8.87c-.12.21-.08.47.12.61l2.03 1.58c-.05.3-.09.63-.09.94s.02.64.07.94l-2.03 1.58a.49.49 0 0 0-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .44-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32c.12-.22.07-.47-.12-.61l-2.01-1.58zM12 15.6c-1.98 0-3.6-1.62-3.6-3.6s1.62-3.6 3.6-3.6 3.6 1.62 3.6 3.6-1.62 3.6-3.6 3.6z"
                }
            }
        }
        Shape {
            visible: ((control).iconSymbol === "close")
            anchors {
                centerIn: parent
            }
            width: 16.0
            height: 16.0
            scale: ((control).iconSize / 16)
            preferredRendererType: (Shape).CurveRenderer
            antialiasing: true
            ShapePath {
                strokeWidth: 1.6
                strokeColor: (iconContent).resolvedColor
                fillColor: "transparent"
                capStyle: (ShapePath).SquareCap
                startX: 4.0
                startY: 4.0
                PathLine {
                    x: 12.0
                    y: 12.0
                }
                PathMove {
                    x: 12.0
                    y: 4.0
                }
                PathLine {
                    x: 4.0
                    y: 12.0
                }
            }
        }
        Shape {
            visible: ((control).iconSymbol === "refresh")
            anchors {
                centerIn: parent
            }
            width: 24.0
            height: 24.0
            scale: ((control).iconSize / 24)
            preferredRendererType: (Shape).CurveRenderer
            antialiasing: true
            ShapePath {
                strokeWidth: 0.0
                fillColor: (iconContent).resolvedColor
                PathSvg {
                    path: "M17.65 6.35A7.958 7.958 0 0 0 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08A5.99 5.99 0 0 1 12 18c-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"
                }
            }
        }
        Rectangle {
            visible: ((control).iconSymbol === "minimize")
            anchors {
                centerIn: parent
            }
            width: (Math).round(((control).iconSize * 0.7))
            height: 2.0
            color: (parent).resolvedColor
        }
        Rectangle {
            visible: ((control).iconSymbol === "maximize")
            anchors {
                centerIn: parent
            }
            width: (Math).round(((control).iconSize * 0.7))
            height: width
            color: "transparent"
            border {
                color: (parent).resolvedColor
                width: 1.5
            }
        }
    }
}
