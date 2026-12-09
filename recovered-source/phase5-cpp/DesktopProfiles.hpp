#pragma once

#include <QtCore/QJsonObject>
#include <QtCore/QString>

namespace mobicore_recovery::desktop_evidence {

QJsonObject appendTapComponent(QJsonObject profile, const QString& id, double adjustedX, double y);
float invertTapAspect(float displayedX, float scale);
bool usesMobicoreExportFormat(const QString& localFilename);
QString normalizePlatformChoice(const QString& choice);

}
