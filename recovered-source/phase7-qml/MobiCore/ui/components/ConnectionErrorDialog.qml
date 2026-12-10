// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../design"

Dialog {
    id: dialog
    objectName: "connectionErrorDialog"
    readonly property bool en: ((appController).currentLanguage === 1)
    property string code: ""
    property string heading: ""
    property string detail: ""
    property int seconds: 0.0
    property string actionText: ""
    property string rememberText: ""
    property bool rememberChecked: false
    property bool showReconnect: true
    signal actionRequested(bool remember)
    function showError(errCode, errHeading, errDetail, secs, action, remember) {
        dialog.code = errCode
        dialog.heading = errHeading
        dialog.detail = errDetail
        dialog.seconds = secs
        dialog.actionText = action || ""
        dialog.rememberText = remember || ""
        dialog.rememberChecked = false
        if (!dialog.opened) dialog.open()
    }
    title: heading
    modal: true
    parent: (Overlay).overlay
    anchors {
        centerIn: parent
    }
    width: Math.min(560, parent ? parent.width - 48 : 560)
    closePolicy: (Popup).CloseOnEscape
    padding: 24.0
    topPadding: 4.0
    background: CutFrame {
        cutSize: (Theme).cutLg
        fillColor: (Theme).panel
        borderColor: (Theme).error
        borderWidth: 1.0
    }
    Overlay.modal: Rectangle {
        color: (Theme).overlay
    }
    header: Item {
        implicitWidth: ((titleLabel).implicitWidth + 48)
        implicitHeight: 60.0
        Row {
            anchors {
                left: (parent).left
                leftMargin: 24.0
                right: (parent).right
                rightMargin: 24.0
                bottom: (parent).bottom
                bottomMargin: 8.0
            }
            spacing: 10.0
            Rectangle {
                width: 8.0
                height: 8.0
                color: (Theme).error
                anchors {
                    verticalCenter: (parent).verticalCenter
                }
            }
            Text {
                id: titleLabel
                width: ((parent).width - 18)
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
    }
    ColumnLayout {
        width: (parent).width
        spacing: 14.0
        Text {
            Layout.fillWidth: true
            text: (dialog).detail
            wrapMode: (Text).WordWrap
            font {
                family: (Typography).fontFamily
                pixelSize: (Typography).sizeSmall
            }
            color: (Theme).textSecondary
            lineHeight: 1.25
            renderType: (Text).QtRendering
        }
        Text {
            text: (((I18n).t((appController).currentLanguage, "Mã lỗi %1 · đã kéo dài %2 giây", "Error code %1 · lasted %2 s")).arg((dialog).code)).arg((dialog).seconds)
            font {
                family: (Typography).fontFamilyMono
                pixelSize: (Typography).sizeMicro
            }
            color: (Theme).textMuted
            renderType: (Text).QtRendering
        }
        Item {
            visible: (((dialog).rememberText).length > 0)
            Layout.fillWidth: true
            implicitHeight: 22.0
            Row {
                spacing: 10.0
                anchors {
                    verticalCenter: (parent).verticalCenter
                }
                Rectangle {
                    width: 14.0
                    height: 14.0
                    anchors {
                        verticalCenter: (parent).verticalCenter
                    }
                    color: "transparent"
                    border {
                        width: 1.0
                        color: ((dialog).rememberChecked ? (Theme).accent : ((rememberMouse).containsMouse ? (Theme).controlBorderHover : (Theme).controlBorder))
                    }
                    Rectangle {
                        anchors {
                            centerIn: parent
                        }
                        width: 6.0
                        height: 6.0
                        color: (Theme).accent
                        visible: (dialog).rememberChecked
                    }
                }
                Text {
                    text: (dialog).rememberText
                    font {
                        family: (Typography).fontFamily
                        pixelSize: (Typography).sizeCaption
                    }
                    color: (Theme).textSecondary
                    renderType: (Text).QtRendering
                }
            }
            MouseArea {
                id: rememberMouse
                anchors {
                    fill: parent
                }
                hoverEnabled: true
                cursorShape: (Qt).PointingHandCursor
                onClicked: { dialog.rememberChecked = !dialog.rememberChecked }
            }
        }
        Flow {
            Layout.fillWidth: true
            Layout.topMargin: 4.0
            spacing: (Spacing).xs
            GamingButton {
                objectName: "connectionErrorAction"
                visible: (((dialog).actionText).length > 0)
                text: (dialog).actionText
                isPrimary: true
                compact: true
                onClicked: { let remember = dialog.rememberChecked; dialog.close(); dialog.actionRequested(remember) }
            }
            GamingButton {
                objectName: "connectionErrorReconnect"
                visible: (dialog).showReconnect
                text: (I18n).t((appController).currentLanguage, "Kết nối lại", "Reconnect")
                isPrimary: (((dialog).actionText).length === 0)
                compact: true
                onClicked: { (dialog).close(); (appController).reconnectIos() }
            }
            GamingButton {
                objectName: "connectionErrorSendLogs"
                text: (I18n).t((appController).currentLanguage, "Gửi log cho hỗ trợ", "Send logs to support")
                compact: true
                onClicked: { (dialog).close(); (appController).openSupportLogDialog() }
            }
            GamingButton {
                objectName: "connectionErrorOk"
                text: ((((dialog).actionText).length > 0) ? (I18n).t((appController).currentLanguage, "Để tôi tự tắt", "I'll close it myself") : (I18n).t((appController).currentLanguage, "Đã hiểu", "Got it"))
                compact: true
                onClicked: { (dialog).close() }
            }
        }
    }
}
