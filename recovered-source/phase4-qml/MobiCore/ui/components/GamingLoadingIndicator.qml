// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Shapes
import "../design"

Item {
    id: root
    property bool running: true
    property color color: (Theme).accent
    implicitWidth: 20.0
    implicitHeight: 20.0
    Item {
        id: scaler
        width: 20.0
        height: 20.0
        anchors {
            centerIn: parent
        }
        scale: ((Math).min((root).width, (root).height) / 20)
        transformOrigin: (Item).Center
        Shape {
            id: spinnerShape
            anchors {
                fill: parent
            }
            preferredRendererType: (Shape).CurveRenderer
            asynchronous: false
            ShapePath {
                strokeWidth: 2.0
                strokeColor: (Qt).rgba(((root).color).r, ((root).color).g, ((root).color).b, 0.15)
                fillColor: "transparent"
                capStyle: (ShapePath).RoundCap
                startX: 10.0
                startY: 2.0
                PathArc {
                    x: 10.0
                    y: 18.0
                    radiusX: 8.0
                    radiusY: 8.0
                }
                PathArc {
                    x: 10.0
                    y: 2.0
                    radiusX: 8.0
                    radiusY: 8.0
                }
            }
            ShapePath {
                strokeWidth: 2.2
                strokeColor: (root).color
                fillColor: "transparent"
                capStyle: (ShapePath).RoundCap
                startX: 10.0
                startY: 2.0
                PathArc {
                    x: 18.0
                    y: 10.0
                    radiusX: 8.0
                    radiusY: 8.0
                }
            }
            RotationAnimation on rotation {
                objectName: "loadingRotationAnimator"
                from: 0.0
                to: 360.0
                duration: 850.0
                loops: (Animation).Infinite
                running: ((root).running && (root).visible)
            }
        }
    }
}
