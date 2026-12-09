// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Layouts
import "../design"

Item {
    id: root
    property string title: ""
    property string subtitle: ""
    implicitHeight: ((layout).implicitHeight + (Spacing).sm)
    ColumnLayout {
        id: layout
        anchors {
            fill: parent
        }
        spacing: (Spacing).xs
        Text {
            Layout.fillWidth: true
            text: (root).title
            font {
                family: (Typography).fontFamilyHeading
                pixelSize: (((root).width < 560) ? (Typography).sizeH2 : 28)
                weight: (Typography).weightSemiBold
                letterSpacing: -0.3
            }
            color: (Theme).textPrimary
            renderType: (Text).QtRendering
        }
        Text {
            Layout.fillWidth: true
            text: (root).subtitle
            font {
                family: (Typography).fontFamily
                pixelSize: (Typography).sizeSmall
            }
            color: (Theme).textSecondary
            wrapMode: (Text).WordWrap
            renderType: (Text).QtRendering
        }
    }
}
