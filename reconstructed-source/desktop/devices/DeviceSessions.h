#pragma once

#include <QObject>
#include <QProcess>
#include <QVariantList>

class DeviceSessions final : public QObject {
    Q_OBJECT
    Q_PROPERTY(QVariantList androidDevices READ androidDevices NOTIFY androidDevicesChanged)
    Q_PROPERTY(QVariantList iosDevices READ iosDevices NOTIFY iosDevicesChanged)
    Q_PROPERTY(QString androidStatus READ androidStatus NOTIFY androidStatusChanged)
    Q_PROPERTY(QString iosStatus READ iosStatus NOTIFY iosStatusChanged)
    Q_PROPERTY(bool streaming READ streaming NOTIFY streamingChanged)
    Q_PROPERTY(QString adbPath MEMBER adbPath_ NOTIFY toolsChanged)
    Q_PROPERTY(QString scrcpyPath MEMBER scrcpyPath_ NOTIFY toolsChanged)
    Q_PROPERTY(QString iosPython MEMBER iosPython_ NOTIFY toolsChanged)

public:
    explicit DeviceSessions(QObject *parent = nullptr);
    ~DeviceSessions() override;
    static QVariantList parseAdbDevices(const QByteArray &output);
    QVariantList androidDevices() const { return androidDevices_; }
    QVariantList iosDevices() const { return iosDevices_; }
    QString androidStatus() const { return androidStatus_; }
    QString iosStatus() const { return iosStatus_; }
    bool streaming() const { return stream_.state() != QProcess::NotRunning; }
    void setAllowed(bool allowed);

    Q_INVOKABLE void configureTools(const QString &adb, const QString &scrcpy, const QString &iosPython);
    Q_INVOKABLE void scanAndroid();
    Q_INVOKABLE void scanIos();
    Q_INVOKABLE void startAndroid(const QString &serial, bool audio, int maximumSize);
    Q_INVOKABLE void stopAndroid();
    Q_INVOKABLE void tap(const QString &serial, int x, int y);

signals:
    void toolsChanged();
    void androidDevicesChanged();
    void iosDevicesChanged();
    void androidStatusChanged();
    void iosStatusChanged();
    void streamingChanged();

private:
    void setAndroidStatus(const QString &message);
    void setIosStatus(const QString &message);
    bool authorized(const QString &serial) const;
    bool allowed_ = false;
    bool scanning_ = false;
    QString serial_;
    QString adbPath_;
    QString scrcpyPath_;
    QString iosPython_;
    QString iosHelper_;
    QProcess command_;
    QProcess stream_;
    QProcess ios_;
    QVariantList androidDevices_;
    QVariantList iosDevices_;
    QString androidStatus_;
    QString iosStatus_;
};
