// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.
pragma Singleton
import QtQuick
import "I18nCatalog.js" as Catalog

QtObject {
    function t(lang, vi, en) {
        if ((lang === 0)) return vi
        if ((lang === 1)) return en
        if ((lang === 2)) return (Catalog).es(en, vi)
        if ((lang === 3)) return (Catalog).pt(en, vi)
        return en
    }
    function pick(lang, vi, en, es, pt) {
        if ((lang === 1)) return en
        if ((lang === 2)) return es
        if ((lang === 3)) return pt
        return vi
    }
    function code(lang) {
        if ((lang === 1)) return "en"
        if ((lang === 2)) return "es"
        if ((lang === 3)) return "pt"
        return "vi"
    }
    function label(lang) {
        if ((lang === 1)) return "English (US)"
        if ((lang === 2)) return "Español (ES)"
        if ((lang === 3)) return "Português (PT)"
        return "Tiếng Việt (VN)"
    }
}
