// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
pragma Singleton
import QtQuick

QtObject {
    readonly property string fontFamily: "Be Vietnam Pro"
    readonly property string fontFamilyRegular: "Be Vietnam Pro"
    readonly property string fontFamilyMedium: "Be Vietnam Pro Medium"
    readonly property string fontFamilySemiBold: "Be Vietnam Pro SemiBold"
    readonly property string fontFamilyBold: "Be Vietnam Pro"
    readonly property string fontFamilyHeading: "Be Vietnam Pro"
    readonly property string fontFamilyLabel: "Chakra Petch"
    readonly property string fontFamilyMono: "JetBrains Mono"
    readonly property string monoFontFamily: fontFamilyMono
    readonly property int renderType: (Text).QtRendering
    readonly property int sizeEyebrow: 11.0
    readonly property int sizeTitle: 22.0
    readonly property int sizeMicro: 12.0
    readonly property int sizeCaption: 13.0
    readonly property int sizeSmall: 14.0
    readonly property int sizeBody: 15.0
    readonly property int sizeBase: 16.0
    readonly property int sizeH3: 20.0
    readonly property int sizeH2: 24.0
    readonly property int sizeH1: 30.0
    readonly property int sizeDisplay: 38.0
    readonly property int weightNormal: (Font).Normal
    readonly property int weightMedium: (Font).Medium
    readonly property int weightSemiBold: (Font).DemiBold
    readonly property int weightBold: (Font).Bold
    readonly property int weightExtraBold: (Font).ExtraBold
    readonly property int weightBlack: (Font).Black
    readonly property real trackingTight: -0.2
    readonly property real trackingNormal: 0.0
    readonly property real trackingWide: 0.6
    readonly property real trackingHeader: 1.0
    readonly property real trackingTactical: 1.5
    readonly property real trackingEyebrow: 1.2
}
