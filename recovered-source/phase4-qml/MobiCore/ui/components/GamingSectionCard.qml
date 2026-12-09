// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property string sectionTitle: ""
    property string sectionSubtitle: ""
    default property alias content: innerContainer.data
    clip: true
    implicitHeight: ((layout).implicitHeight + ((Spacing).lg * 2))
    implicitWidth: 500.0
    CutFrame {
        anchors {
            fill: parent
        }
        cutSize: (Theme).cutMd
        cutTopLeft: true
        cutBottomRight: true
        cutTopRight: false
        cutBottomLeft: false
        fillColor: (Theme).panel
        borderColor: (Theme).panelBorder
        borderWidth: 1.0
        z: -1.0
    }
    ColumnLayout {
        id: layout
        anchors {
            fill: parent
            margins: (Spacing).lg
        }
        spacing: (Spacing).md
        ColumnLayout {
            visible: (((root).sectionTitle).length > 0)
            Layout.fillWidth: true
            Layout.minimumWidth: 0.0
            spacing: (Spacing).xxs
            Text {
                Layout.fillWidth: true
                Layout.minimumWidth: 0.0
                text: (root).sectionTitle
                font {
                    family: (Typography).fontFamily
                    pixelSize: (Typography).sizeBody
                    weight: (Typography).weightSemiBold
                }
                color: (Theme).textPrimary
                elide: (Text).ElideRight
                renderType: (Text).QtRendering
            }
            Text {
                visible: (((root).sectionSubtitle).length > 0)
                Layout.fillWidth: true
                Layout.minimumWidth: 0.0
                wrapMode: (Text).WordWrap
                text: (root).sectionSubtitle
                font {
                    family: (Typography).fontFamily
                    pixelSize: (Typography).sizeCaption
                }
                color: (Theme).textSecondary
                renderType: (Text).QtRendering
            }
        }
        Item {
            id: innerContainer
            Layout.fillWidth: true
            implicitHeight: (childrenRect).height
        }
    }
}
