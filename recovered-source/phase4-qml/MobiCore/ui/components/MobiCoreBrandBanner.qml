// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property real emblemSize: 48.0
    property real wordmarkHeight: 26.0
    property bool vertical: false
    implicitHeight: (vertical ? ((emblemSize + wordmarkHeight) + 12) : (Math).max(emblemSize, wordmarkHeight))
    implicitWidth: (vertical ? (Math).max(emblemSize, (wordmarkHeight * (590 / 126))) : ((emblemSize + 12) + (wordmarkHeight * (590 / 126))))
    Item {
        anchors {
            fill: parent
        }
        RowLayout {
            anchors {
                centerIn: parent
            }
            visible: (!(root).vertical)
            spacing: 12.0
            Image {
                Layout.preferredWidth: (root).emblemSize
                Layout.preferredHeight: (root).emblemSize
                Layout.alignment: (Qt).AlignVCenter
                source: "qrc:/MobiCore/assets/logoappdesktop.png"
                fillMode: (Image).PreserveAspectFit
                smooth: true
                mipmap: true
            }
            Image {
                Layout.preferredHeight: (root).wordmarkHeight
                Layout.preferredWidth: (Math).round(((root).wordmarkHeight * (590 / 126)))
                Layout.alignment: (Qt).AlignVCenter
                source: "qrc:/MobiCore/assets/wordmark_transparent.png"
                fillMode: (Image).PreserveAspectFit
                smooth: true
                mipmap: true
            }
        }
        ColumnLayout {
            anchors {
                centerIn: parent
            }
            visible: (root).vertical
            spacing: 10.0
            Image {
                Layout.preferredWidth: (root).emblemSize
                Layout.preferredHeight: (root).emblemSize
                Layout.alignment: (Qt).AlignHCenter
                source: "qrc:/MobiCore/assets/logoappdesktop.png"
                fillMode: (Image).PreserveAspectFit
                smooth: true
                mipmap: true
            }
            Image {
                Layout.preferredHeight: (root).wordmarkHeight
                Layout.preferredWidth: (Math).round(((root).wordmarkHeight * (590 / 126)))
                Layout.alignment: (Qt).AlignHCenter
                source: "qrc:/MobiCore/assets/wordmark_transparent.png"
                fillMode: (Image).PreserveAspectFit
                smooth: true
                mipmap: true
            }
        }
    }
}
