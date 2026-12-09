// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property real size: 80.0
    property bool showWordmark: false
    property color frameColor: (Theme).textSecondary
    property color keyColor: (Theme).accent
    implicitWidth: (showWordmark ? (size * 3.4) : size)
    implicitHeight: size
    RowLayout {
        anchors {
            fill: parent
        }
        spacing: (Spacing).sm
        Image {
            id: emblemImg
            Layout.preferredWidth: (root).size
            Layout.preferredHeight: (root).size
            Layout.alignment: (Qt).AlignVCenter
            source: "qrc:/MobiCore/assets/logoappdesktop.png"
            fillMode: (Image).PreserveAspectFit
            smooth: true
            mipmap: true
            asynchronous: false
        }
        Image {
            id: wordmarkImg
            visible: (root).showWordmark
            Layout.preferredHeight: ((root).size * 0.45)
            Layout.preferredWidth: (((root).size * 0.45) * (590 / 126))
            Layout.alignment: (Qt).AlignVCenter
            source: "qrc:/MobiCore/assets/wordmark_transparent.png"
            fillMode: (Image).PreserveAspectFit
            smooth: true
            mipmap: true
            asynchronous: false
        }
    }
}
