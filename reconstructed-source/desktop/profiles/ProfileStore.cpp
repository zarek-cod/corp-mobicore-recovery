#include "ProfileStore.h"

#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QRegularExpression>
#include <QSaveFile>
#include <QSet>
#include <QUuid>
#include <algorithm>
#include <cmath>

namespace {
constexpr qint64 MaxProfileBytes = 2 * 1024 * 1024;

QVariantMap validated(const QVariantMap &input)
{
    const auto id = input.value(QStringLiteral("id")).toString();
    const auto name = input.value(QStringLiteral("name")).toString().trimmed();
    const int width = input.value(QStringLiteral("width")).toInt();
    const int height = input.value(QStringLiteral("height")).toInt();
    const auto bindings = input.value(QStringLiteral("bindings")).toList();
    if ((!id.isEmpty() && QUuid::fromString(id).isNull()) || name.isEmpty() || name.size() > 72 ||
        width < 1 || height < 1 || width > 16384 || height > 16384 || bindings.size() > 128)
        return {};
    QVariantList normalized;
    QSet<QString> keys;
    static const QRegularExpression keyPattern(QStringLiteral("^[A-Z0-9]$"));
    for (const auto &entry : bindings) {
        const auto record = entry.toMap();
        const auto key = record.value(QStringLiteral("key")).toString().trimmed().toUpper();
        bool validX = false;
        bool validY = false;
        const double x = record.value(QStringLiteral("x")).toDouble(&validX);
        const double y = record.value(QStringLiteral("y")).toDouble(&validY);
        if (!validX || !validY || !std::isfinite(x) || !std::isfinite(y) || x < 0 || y < 0 || x > 1 || y > 1 ||
            !keyPattern.match(key).hasMatch() || keys.contains(key))
            return {};
        keys.insert(key);
        normalized.append(QVariantMap{{QStringLiteral("key"), key}, {QStringLiteral("x"), x}, {QStringLiteral("y"), y}});
    }
    return {{QStringLiteral("id"), id.isEmpty() ? QUuid::createUuid().toString(QUuid::WithoutBraces) : id},
            {QStringLiteral("name"), name}, {QStringLiteral("width"), width}, {QStringLiteral("height"), height},
            {QStringLiteral("bindings"), normalized}};
}
}

ProfileStore::ProfileStore(QString path, QObject *parent) : QObject(parent), path_(std::move(path))
{
    QFile file(path_);
    if (!file.exists()) return;
    if (file.open(QIODevice::ReadOnly) && file.size() <= MaxProfileBytes) {
        const auto document = QJsonDocument::fromJson(file.read(MaxProfileBytes + 1));
        if (document.isArray()) {
            QSet<QString> ids;
            for (const auto &input : document.array().toVariantList()) {
                const auto clean = validated(input.toMap());
                const auto id = input.toMap().value(QStringLiteral("id")).toString();
                if (clean.isEmpty() || id.isEmpty() || ids.contains(id)) {
                    loadFailed_ = true;
                    break;
                }
                ids.insert(id);
                profiles_.append(clean);
            }
            if (!loadFailed_) return;
            profiles_.clear();
        }
    }
    loadFailed_ = true;
    status_ = tr("El archivo de perfiles contiene datos inválidos o no se pudo leer.");
}

bool ProfileStore::persist(const QVariantList &profiles)
{
    const auto data = QJsonDocument(QJsonArray::fromVariantList(profiles)).toJson();
    QSaveFile file(path_);
    if (loadFailed_ || data.size() > MaxProfileBytes || !file.open(QIODevice::WriteOnly) ||
        file.write(data) != data.size() || !file.commit()) {
        status_ = tr("El archivo de perfiles no se pudo guardar.");
        emit changed();
        return false;
    }
    profiles_ = profiles;
    status_ = tr("Perfiles guardados localmente.");
    emit changed();
    return true;
}

QString ProfileStore::saveProfile(const QVariantMap &input)
{
    const QVariantMap profile = validated(input);
    if (profile.isEmpty()) {
        status_ = tr("Verifica el nombre, las dimensiones y que cada tecla A–Z o 0–9 sea única.");
        emit changed();
        return {};
    }
    QVariantList updated = profiles_;
    for (auto &existing : updated) {
        if (existing.toMap().value(QStringLiteral("id")) == profile.value(QStringLiteral("id"))) {
            existing = profile;
            return persist(updated) ? profile.value(QStringLiteral("id")).toString() : QString();
        }
    }
    updated.append(profile);
    return persist(updated) ? profile.value(QStringLiteral("id")).toString() : QString();
}

bool ProfileStore::removeProfile(const QString &id)
{
    QVariantList updated = profiles_;
    const auto end = std::remove_if(updated.begin(), updated.end(), [&id](const QVariant &profile) {
        return profile.toMap().value(QStringLiteral("id")) == id;
    });
    if (end == updated.end()) return false;
    updated.erase(end, updated.end());
    return persist(updated);
}
