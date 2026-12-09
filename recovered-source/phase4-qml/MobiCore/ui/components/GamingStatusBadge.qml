// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property real fps: 0.0
    property real latencyMs: 0.0
    property bool inGameMode: false
    implicitHeight: 28.0
    implicitWidth: ((layout).implicitWidth + ((Spacing).sm * 2))
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (Theme).cutSm
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: "#E60E1012"
        borderColor: ((root).inGameMode ? (Theme).accent : (Theme).controlBorder)
        borderWidth: 1.0
        Behavior on borderColor {
            ColorAnimation {
                duration: (Theme).durationFast
            }
        }
    }
    RowLayout {
        id: layout
        anchors {
            centerIn: parent
        }
        spacing: (Spacing).xs
        Rectangle {
            implicitWidth: 6.0
            implicitHeight: 6.0
            Layout.preferredWidth: 6.0
            Layout.preferredHeight: 6.0
            Layout.alignment: (Qt).AlignVCenter
            color: (((root).fps > 55) ? (Theme).success : (((root).fps > 25) ? (Theme).warning : (Theme).error))
        }
        Text {
            text: ((Math).round((root).fps) + " fps")
            font {
                family: (Typography).monoFontFamily
                pixelSize: (Typography).sizeMicro
                weight: (Typography).weightMedium
            }
            color: (Theme).textPrimary
            Layout.alignment: (Qt).AlignVCenter
            renderType: (Text).QtRendering
        }
        Rectangle {
            implicitWidth: 1.0
            implicitHeight: 10.0
            Layout.preferredWidth: 1.0
            Layout.preferredHeight: 10.0
            Layout.alignment: (Qt).AlignVCenter
            color: (Theme).controlBorder
        }
        Text {
            text: (((root).latencyMs > 0) ? (("PC " + ((root).latencyMs).toFixed(1)) + " ms") : "PC — ms")
            font {
                family: (Typography).monoFontFamily
                pixelSize: (Typography).sizeMicro
                weight: (Typography).weightMedium
            }
            color: (Theme).textSoft
            renderType: (Text).QtRendering
        }
    }
}
