#pragma once

#include <QString>

struct LicenseResult {
    bool accepted;
    QString message;
};

QString developmentDeviceId();
LicenseResult verifyDevelopmentLicense(const QString &certificatePath, const QString &publicKeyPath,
                                        const QString &deviceId);
