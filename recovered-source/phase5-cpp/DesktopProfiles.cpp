#include "DesktopProfiles.hpp"

#include <QtCore/QJsonArray>

#include <algorithm>

namespace mobicore_recovery::desktop_evidence {
namespace {

float forwardTapAspect(float x, float scale)
{
    x = std::clamp(x, 0.0f, 1.0f);
    const float fromCenter = x - 0.5f;
    if (x > 0.5f) {
        const float weight = fromCenter + fromCenter;
        const float corrected = std::clamp(1.0f - (1.0f - x) / scale, 0.5f, 0.99f);
        return std::clamp(weight * corrected + (1.0f - weight) * (fromCenter + 0.5f), 0.5f, 0.99f);
    }
    const float weight = x + x;
    const float corrected = std::clamp(x / scale, 0.01f, 0.5f);
    return std::clamp((1.0f - weight) * corrected + (fromCenter + 0.5f) * weight, 0.01f, 0.5f);
}

}

// Bisection in 0x141ae5810. The original caller determines whether its aspect correction applies.
float invertTapAspect(float displayedX, float scale)
{
    const float target = std::clamp(displayedX, 0.01f, 0.99f);
    float low = 0.0f;
    float high = 1.0f;
    for (int iteration = 0; iteration < 32; ++iteration) {
        const float mid = (low + high) * 0.5f;
        if (forwardTapAspect(mid, scale) < target) {
            low = mid;
        } else {
            high = mid;
        }
    }
    return std::clamp((low + high) * 0.5f, 0.01f, 0.99f);
}

// JSON assembly in ProfileWorkspace::addTapAt. The caller supplies the generated ID
// and the X returned by the original coordinate helper.
QJsonObject appendTapComponent(QJsonObject profile, const QString& id, double adjustedX, double y)
{
    const QJsonObject position{{QStringLiteral("x"), std::clamp(adjustedX, 0.02, 0.98)},
                               {QStringLiteral("y"), std::clamp(y, 0.02, 0.98)}};
    const QJsonObject tap{{QStringLiteral("id"), id},
                          {QStringLiteral("type"), QStringLiteral("tap")},
                          {QStringLiteral("name"), QStringLiteral("Tap")},
                          {QStringLiteral("binding"), QStringLiteral("")},
                          {QStringLiteral("mode"), QStringLiteral("hold")},
                          {QStringLiteral("hold"), true},
                          {QStringLiteral("pos"), position}};
    const QString key = QStringLiteral("components");
    QJsonArray components = profile.value(key).toArray();
    components.append(tap);
    profile.insert(key, components);
    return profile;
}

bool usesMobicoreExportFormat(const QString& localFilename)
{
    return localFilename.endsWith(QLatin1StringView(".mobicore"), Qt::CaseSensitive);
}

QString normalizePlatformChoice(const QString& choice)
{
    return choice.compare(QLatin1StringView("ios"), Qt::CaseInsensitive) == 0
        ? QStringLiteral("ios") : QStringLiteral("android");
}

}
