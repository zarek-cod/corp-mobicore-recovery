#include "DeviceSessions.h"

#include <QCoreApplication>
#include <QDir>
#include <QFileInfo>
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonArray>
#include <QProcessEnvironment>
#include <QRegularExpression>
#include <QStandardPaths>
#include <QTimer>

namespace {
QString toolPath(const QString &directory, const QString &name)
{
    if (!directory.isEmpty())
        return QDir(directory).absoluteFilePath(name);
    return QStandardPaths::findExecutable(name);
}

bool isTool(const QString &path)
{
    const QFileInfo file(path);
    return file.isAbsolute() && file.isFile();
}

void capDuration(QProcess &process, int milliseconds)
{
    QObject::connect(&process, &QProcess::started, &process, [&process, milliseconds] {
        const auto pid = process.processId();
        QTimer::singleShot(milliseconds, &process, [&process, pid] {
            if (process.state() == QProcess::Running && process.processId() == pid) process.kill();
        });
    });
}
}

DeviceSessions::DeviceSessions(QObject *parent) : QObject(parent)
{
    const QString directory = qEnvironmentVariable("MOBICORE_ANDROID_TOOLS");
    adbPath_ = toolPath(directory, QStringLiteral("adb.exe"));
    scrcpyPath_ = toolPath(directory, QStringLiteral("scrcpy.exe"));
    iosPython_ = qEnvironmentVariable("MOBICORE_IOS_PYTHON");
    iosHelper_ = QDir(QCoreApplication::applicationDirPath()).filePath(QStringLiteral("probe_ios.py"));
    setAndroidStatus(tr("Conecta un dispositivo y autorízalo en Android."));
    setIosStatus(tr("La detección iOS consulta el servicio USB local."));
    capDuration(command_, 5000);
    capDuration(ios_, 7000);

    connect(&command_, &QProcess::finished, this, [this](int code, QProcess::ExitStatus status) {
        const bool scan = scanning_;
        scanning_ = false;
        const auto output = command_.readAllStandardOutput();
        command_.readAllStandardError();
        if (code != 0 || status != QProcess::NormalExit) {
            setAndroidStatus(scan ? tr("ADB no pudo consultar los dispositivos.") : tr("ADB no pudo enviar el toque."));
            return;
        }
        if (scan) {
            androidDevices_ = parseAdbDevices(output);
            emit androidDevicesChanged();
            setAndroidStatus(androidDevices_.isEmpty() ? tr("ADB no detectó dispositivos.") :
                             tr("Selecciona un dispositivo con estado device."));
        }
    });
    connect(&command_, &QProcess::errorOccurred, this, [this](QProcess::ProcessError error) {
        if (error == QProcess::FailedToStart) {
            scanning_ = false;
            setAndroidStatus(tr("No se pudo ejecutar ADB."));
        }
    });
    connect(&stream_, &QProcess::stateChanged, this, &DeviceSessions::streamingChanged);
    connect(&stream_, &QProcess::started, this, [this] { setAndroidStatus(tr("Cliente scrcpy iniciado en una ventana externa.")); });
    connect(&stream_, &QProcess::readyReadStandardOutput, this, [this] { stream_.readAllStandardOutput(); });
    connect(&stream_, &QProcess::readyReadStandardError, this, [this] { stream_.readAllStandardError(); });
    connect(&stream_, &QProcess::finished, this, [this](int code, QProcess::ExitStatus status) {
        serial_.clear();
        setAndroidStatus(code == 0 && status == QProcess::NormalExit ? tr("Sesión Android cerrada.") :
                         tr("scrcpy terminó con código %1.").arg(code));
    });
    connect(&stream_, &QProcess::errorOccurred, this, [this](QProcess::ProcessError error) {
        if (error == QProcess::FailedToStart) {
            serial_.clear();
            setAndroidStatus(tr("No se pudo ejecutar scrcpy."));
        }
    });
    connect(&ios_, &QProcess::finished, this, [this](int code, QProcess::ExitStatus status) {
        const auto payload = QJsonDocument::fromJson(ios_.readAllStandardOutput()).object();
        ios_.readAllStandardError();
        iosDevices_ = payload.value(QStringLiteral("devices")).toArray().toVariantList();
        emit iosDevicesChanged();
        if (code != 0 || status != QProcess::NormalExit)
            setIosStatus(payload.value(QStringLiteral("status")).toString(tr("El diagnóstico iOS falló.")));
        else
            setIosStatus(iosDevices_.isEmpty() ? tr("El servicio USB no devolvió dispositivos iOS.") :
                         tr("iOS detectado. La detección no concede acceso a la pantalla o a la entrada."));
    });
    connect(&ios_, &QProcess::errorOccurred, this, [this](QProcess::ProcessError error) {
        if (error == QProcess::FailedToStart)
            setIosStatus(tr("No se pudo ejecutar Python para iOS."));
    });
}

DeviceSessions::~DeviceSessions()
{
    for (QProcess *process : {&command_, &stream_, &ios_}) {
        process->disconnect(this);
        if (process->state() == QProcess::NotRunning) continue;
        process->terminate();
        if (!process->waitForFinished(500)) {
            process->kill();
            process->waitForFinished(500);
        }
    }
}

QVariantList DeviceSessions::parseAdbDevices(const QByteArray &output)
{
    static const QRegularExpression item(QStringLiteral(R"(^([\w.:%\[\]-]{1,160})\s+(device|unauthorized|offline|recovery|sideload|bootloader)(\s.*)?$)"));
    QVariantList list;
    for (const auto &line : QString::fromUtf8(output).split(u'\n')) {
        const auto match = item.match(line.trimmed());
        if (match.hasMatch())
            list.append(QVariantMap{{QStringLiteral("serial"), match.captured(1)}, {QStringLiteral("state"), match.captured(2)}});
    }
    return list;
}

void DeviceSessions::setAllowed(bool allowed)
{
    allowed_ = allowed;
    if (!allowed_) {
        stopAndroid();
        if (command_.state() != QProcess::NotRunning) command_.kill();
        if (ios_.state() != QProcess::NotRunning) ios_.kill();
    }
}

void DeviceSessions::configureTools(const QString &adb, const QString &scrcpy, const QString &iosPython)
{
    if (streaming() || command_.state() != QProcess::NotRunning || ios_.state() != QProcess::NotRunning)
        return;
    adbPath_ = QDir::fromNativeSeparators(adb.trimmed());
    scrcpyPath_ = QDir::fromNativeSeparators(scrcpy.trimmed());
    iosPython_ = QDir::fromNativeSeparators(iosPython.trimmed());
    androidDevices_.clear();
    emit androidDevicesChanged();
    emit toolsChanged();
}

void DeviceSessions::setAndroidStatus(const QString &message)
{
    androidStatus_ = message;
    emit androidStatusChanged();
}

void DeviceSessions::setIosStatus(const QString &message)
{
    iosStatus_ = message;
    emit iosStatusChanged();
}

bool DeviceSessions::authorized(const QString &serial) const
{
    if (!allowed_ || serial.isEmpty()) return false;
    for (const auto &device : androidDevices_) {
        const auto entry = device.toMap();
        if (entry.value(QStringLiteral("serial")) == serial && entry.value(QStringLiteral("state")) == QStringLiteral("device"))
            return true;
    }
    return false;
}

void DeviceSessions::scanAndroid()
{
    if (!allowed_ || command_.state() != QProcess::NotRunning) return;
    androidDevices_.clear();
    emit androidDevicesChanged();
    if (!isTool(adbPath_)) {
        setAndroidStatus(tr("Configura la ruta absoluta de adb.exe."));
        return;
    }
    scanning_ = true;
    setAndroidStatus(tr("Consultando dispositivos ADB…"));
    command_.start(adbPath_, {QStringLiteral("devices"), QStringLiteral("-l")});
}

void DeviceSessions::scanIos()
{
    if (!allowed_ || ios_.state() != QProcess::NotRunning) return;
    if (!isTool(iosPython_) || !QFileInfo::exists(iosHelper_)) {
        setIosStatus(tr("Configura el Python con pymobiledevice3 en Ajustes."));
        return;
    }
    setIosStatus(tr("Consultando usbmux local…"));
    ios_.start(iosPython_, {iosHelper_});
}

void DeviceSessions::startAndroid(const QString &serial, bool audio, int maximumSize)
{
    if (!authorized(serial) || streaming()) return;
    if (!isTool(scrcpyPath_) || !isTool(adbPath_) || maximumSize < 256 || maximumSize > 4096) {
        setAndroidStatus(tr("Configura scrcpy y una resolución válida."));
        return;
    }
    auto environment = QProcessEnvironment::systemEnvironment();
    environment.insert(QStringLiteral("ADB"), QDir::toNativeSeparators(adbPath_));
    stream_.setProcessEnvironment(environment);
    stream_.setWorkingDirectory(QFileInfo(scrcpyPath_).absolutePath());
    QStringList arguments{QStringLiteral("--serial"), serial, QStringLiteral("--max-size"), QString::number(maximumSize),
                          QStringLiteral("--window-title"), QStringLiteral("MobiCore Recovery · Android")};
    if (!audio) arguments.append(QStringLiteral("--no-audio"));
    serial_ = serial;
    stream_.start(scrcpyPath_, arguments);
}

void DeviceSessions::stopAndroid()
{
    if (!streaming()) return;
    stream_.terminate();
    const auto pid = stream_.processId();
    QTimer::singleShot(1500, this, [this, pid] { if (streaming() && stream_.processId() == pid) stream_.kill(); });
}

void DeviceSessions::tap(const QString &serial, int x, int y)
{
    if (!authorized(serial) || serial != serial_ || stream_.state() != QProcess::Running ||
        command_.state() != QProcess::NotRunning || x < 0 || x > 16383 || y < 0 || y > 16383)
        return;
    command_.start(adbPath_, {QStringLiteral("-s"), serial, QStringLiteral("shell"), QStringLiteral("input"),
                             QStringLiteral("tap"), QString::number(x), QString::number(y)});
}
