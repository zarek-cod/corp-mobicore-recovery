#include "../../recovered-source/phase5-cpp/DesktopProfiles.hpp"

#include <QtCore/QJsonArray>

#include <cmath>
#include <stdexcept>

using namespace mobicore_recovery::desktop_evidence;

void check(bool condition, const char* description)
{
    if (!condition) {
        throw std::runtime_error(description);
    }
}

int main()
{
    const QString id = QStringLiteral("46b53131-2baf-4252-b136-ddca50cfca44");
    const QString componentsKey = QStringLiteral("components");
    const QJsonObject existing{{QStringLiteral("name"), QStringLiteral("fixture")}};
    const QJsonObject profile{{QStringLiteral("custom"), true}, {componentsKey, QJsonArray{existing}}};
    const QJsonObject result = appendTapComponent(profile, id, -0.25, 1.5);
    const QJsonArray elements = result.value(componentsKey).toArray();
    check(result.value(QStringLiteral("custom")).toBool(), "profile fields preserved");
    check(elements.size() == 2 && elements[0].toObject() == existing, "append instead of replacing");
    const QJsonObject tap = elements[1].toObject();
    const QJsonObject pos = tap.value(QStringLiteral("pos")).toObject();
    check(tap.size() == 7 && tap.value(QStringLiteral("id")).toString() == id, "seven-field shape and ID");
    check(tap.value(QStringLiteral("type")).toString() == QStringLiteral("tap"), "component type");
    check(tap.value(QStringLiteral("binding")).isString() && tap.value(QStringLiteral("binding")).toString().isEmpty(),
        "empty binding as a string");
    check(tap.value(QStringLiteral("mode")).toString() == QStringLiteral("hold") &&
        tap.value(QStringLiteral("hold")).toBool(), "hold defaults");
    check(pos.value(QStringLiteral("x")).toDouble() == 0.02 &&
        pos.value(QStringLiteral("y")).toDouble() == 0.98, "clamped position");
    check(usesMobicoreExportFormat(QStringLiteral("tap.mobicore")), "package suffix");
    check(!usesMobicoreExportFormat(QStringLiteral("tap.MOBICORE")), "case-sensitive suffix");
    check(normalizePlatformChoice(QStringLiteral("iOS")) == QStringLiteral("ios"), "iOS comparison");
    check(normalizePlatformChoice(QStringLiteral("unknown")) == QStringLiteral("android"), "fallback Android");
    check(std::abs(invertTapAspect(0.1875f, 2.0f) - 0.25f) < 1.0e-6f, "lower-half aspect inverse");
    check(std::abs(invertTapAspect(0.8125f, 2.0f) - 0.75f) < 1.0e-6f, "upper-half aspect inverse");
    check(std::abs(invertTapAspect(0.5f, 1.0f) - 0.5f) < 1.0e-6f, "neutral aspect center");
}
