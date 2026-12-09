// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import "EditorStrings.js" as EditorStrings
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../design"

Dialog {
    id: dialog
    function tr(value) {
        return (EditorStrings).translate(value, (appController).currentLanguage)
    }
    property var workspace
    title: (dialog).tr("Hồ sơ có thay đổi chưa lưu")
    modal: true
    anchors {
        centerIn: parent
    }
    closePolicy: (Popup).NoAutoClose
    padding: 24.0
    topPadding: 4.0
    background: CutFrame {
        cutSize: (Theme).cutLg
        fillColor: (Theme).panel
        borderColor: (Theme).controlBorder
        borderWidth: 1.0
    }
    Overlay.modal: Rectangle {
        color: (Theme).overlay
    }
    header: Item {
        implicitWidth: ((titleLabel).implicitWidth + 48)
        implicitHeight: 60.0
        Text {
            id: titleLabel
            anchors {
                left: (parent).left
                leftMargin: 24.0
                right: (parent).right
                rightMargin: 24.0
                bottom: (parent).bottom
                bottomMargin: 8.0
            }
            text: (dialog).title
            font {
                family: (Typography).fontFamily
                pixelSize: (Typography).sizeBase
                weight: (Typography).weightSemiBold
            }
            color: (Theme).textPrimary
            elide: (Text).ElideRight
            renderType: (Text).QtRendering
        }
    }
    RowLayout {
        spacing: (Spacing).xs
        GamingButton {
            text: (dialog).tr("Lưu")
            isPrimary: true
            compact: true
            onClicked: { ((dialog).workspace).resolveUnsaved("save") }
        }
        GamingButton {
            text: (dialog).tr("Bỏ thay đổi")
            isDanger: true
            compact: true
            onClicked: { ((dialog).workspace).resolveUnsaved("discard") }
        }
        GamingButton {
            text: (dialog).tr("Tiếp tục sửa")
            compact: true
            onClicked: { ((dialog).workspace).resolveUnsaved("cancel") }
        }
    }
    Connections {
        target: (dialog).workspace
        function onUnsavedPromptChanged() {
            if (((dialog).workspace).unsavedPrompt) { (dialog).open() } else { (dialog).close() }
        }
    }
}
