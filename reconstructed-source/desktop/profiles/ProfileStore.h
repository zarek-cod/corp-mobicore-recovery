#pragma once

#include <QObject>
#include <QVariantList>

class ProfileStore final : public QObject {
    Q_OBJECT
    Q_PROPERTY(QVariantList profiles READ profiles NOTIFY changed)
    Q_PROPERTY(QString status READ status NOTIFY changed)

public:
    explicit ProfileStore(QString path, QObject *parent = nullptr);
    QVariantList profiles() const { return profiles_; }
    QString status() const { return status_; }
    Q_INVOKABLE QString saveProfile(const QVariantMap &input);
    Q_INVOKABLE bool removeProfile(const QString &id);

signals:
    void changed();

private:
    bool persist(const QVariantList &profiles);
    QString path_;
    QVariantList profiles_;
    QString status_;
    bool loadFailed_ = false;
};
