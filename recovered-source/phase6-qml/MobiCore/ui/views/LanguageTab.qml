// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Basic
import QtQuick.Layouts
import "../design"
import "../components"

ScrollView {
    id: root
    readonly property int lang: (appController).currentLanguage
    readonly property bool en: ((appController).currentLanguage === 1)
    contentWidth: availableWidth
    contentHeight: ((langRootCol).implicitHeight + ((Spacing).lg * 2))
    clip: true
    Component.onCompleted: { if ((root).contentItem && ("boundsBehavior" in (root).contentItem)) { root.contentItem.boundsBehavior = (Flickable).StopAtBounds; root.contentItem.flickDeceleration = 3200; root.contentItem.maximumFlickVelocity = 2600 } }
    ScrollBar.vertical: ScrollBar {
        policy: (ScrollBar).AsNeeded
        width: 6.0
        background: Rectangle {
            implicitWidth: 6.0
            color: "transparent"
        }
        contentItem: Rectangle {
            implicitWidth: 4.0
            color: ((parent).pressed ? (Theme).accent : ((parent).hovered ? (Theme).controlBorderHover : (Theme).controlBorder))
        }
    }
    ColumnLayout {
        id: langRootCol
        width: (root).availableWidth
        spacing: 32.0
        FeatureIssues {
            objectName: "languageIssues"
            Layout.fillWidth: true
            surface: "settings"
        }
        CutFrame {
            Layout.fillWidth: true
            implicitHeight: (langCol).implicitHeight
            cutSize: 11.0
            cutTopLeft: true
            cutBottomRight: true
            fillColor: "transparent"
            borderColor: "transparent"
            borderWidth: 1.0
            ColumnLayout {
                id: langCol
                anchors {
                    fill: parent
                    margins: 0.0
                }
                spacing: 14.0
                DeckSectionHeader {
                    iconName: "language"
                    titleText: (I18n).pick((root).lang, "NGÔN NGỮ GIAO DIỆN", "INTERFACE LANGUAGE", "IDIOMA DE LA INTERFAZ", "IDIOMA DA INTERFACE")
                    metaText: (I18n).label((root).lang)
                }
                GridLayout {
                    Layout.fillWidth: true
                    columns: 2.0
                    rowSpacing: 10.0
                    columnSpacing: 10.0
                    GamingOptionTile {
                        Layout.fillWidth: true
                        Layout.preferredWidth: 1.0
                        Layout.minimumWidth: 0.0
                        implicitHeight: 68.0
                        title: "Español"
                        subtitle: "Español (ES / LATAM)"
                        selected: ((appController).currentLanguage === 2)
                        objectName: "languageSpanish"
                        onClicked: { if (((appController).currentLanguage !== 2)) { (appController).setCurrentLanguage(2) } }
                    }
                    GamingOptionTile {
                        Layout.fillWidth: true
                        Layout.preferredWidth: 1.0
                        Layout.minimumWidth: 0.0
                        implicitHeight: 68.0
                        title: "English"
                        subtitle: "United States (EN)"
                        selected: ((appController).currentLanguage === 1)
                        objectName: "languageEnglish"
                        onClicked: { if (((appController).currentLanguage !== 1)) { (appController).setCurrentLanguage(1) } }
                    }
                    GamingOptionTile {
                        Layout.fillWidth: true
                        Layout.preferredWidth: 1.0
                        Layout.minimumWidth: 0.0
                        implicitHeight: 68.0
                        title: "Português"
                        subtitle: "Português (BR / PT)"
                        selected: ((appController).currentLanguage === 3)
                        objectName: "languagePortuguese"
                        onClicked: { if (((appController).currentLanguage !== 3)) { (appController).setCurrentLanguage(3) } }
                    }
                    GamingOptionTile {
                        Layout.fillWidth: true
                        Layout.preferredWidth: 1.0
                        Layout.minimumWidth: 0.0
                        implicitHeight: 68.0
                        title: "Tiếng Việt"
                        subtitle: (I18n).pick((root).lang, "Việt Nam (VI)", "Vietnamese (VI)", "Vietnamita (VI)", "Vietnamita (VI)")
                        selected: ((appController).currentLanguage === 0)
                        objectName: "languageVietnamese"
                        onClicked: { if (((appController).currentLanguage !== 0)) { (appController).setCurrentLanguage(0) } }
                    }
                }
            }
        }
    }
}
