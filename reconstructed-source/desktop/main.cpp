#include "devices/DeviceSessions.h"
#include "licensing/DevLicense.h"
#include "profiles/ProfileStore.h"

#include <QClipboard>
#include <QCommandLineParser>
#include <QDir>
#include <QFile>
#include <QFontDatabase>
#include <QGuiApplication>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QQuickStyle>
#include <QQuickWindow>
#include <QSettings>
#include <QStandardPaths>
#include <QTextStream>
#include <QTimer>
#include <QVariant>
#include <algorithm>
#include <memory>

class DevAccess final : public QObject {
    Q_OBJECT
    Q_PROPERTY(bool granted READ granted NOTIFY changed)
    Q_PROPERTY(QString message READ message NOTIFY changed)
    Q_PROPERTY(QString certPath READ certPath NOTIFY changed)
    Q_PROPERTY(QString trustPath READ trustPath NOTIFY changed)
    Q_PROPERTY(QString deviceId READ deviceId CONSTANT)

public:
    explicit DevAccess(const QDir &dir) : deviceId_(developmentDeviceId()),
        settings_(dir.filePath(QStringLiteral("settings.ini")), QSettings::IniFormat)
    {
        cert_ = settings_.value(QStringLiteral("license/cert"), dir.filePath(QStringLiteral("owner.devlic"))).toString();
        trust_ = settings_.value(QStringLiteral("license/trust"), dir.filePath(QStringLiteral("trust.ed25519"))).toString();
        refresh();
        timer_.setInterval(2000);
        connect(&timer_, &QTimer::timeout, this, &DevAccess::refresh);
        timer_.start();
    }
    bool granted() const { return result_.accepted; }
    QString message() const { return result_.message; }
    QString certPath() const { return cert_; }
    QString trustPath() const { return trust_; }
    QString deviceId() const { return deviceId_; }
    Q_INVOKABLE void copyDeviceId() { QGuiApplication::clipboard()->setText(deviceId_); }
    Q_INVOKABLE void activate(const QString &certificate, const QString &trust)
    {
        cert_ = QDir::fromNativeSeparators(certificate.trimmed());
        trust_ = QDir::fromNativeSeparators(trust.trimmed());
        const auto verified = verifyDevelopmentLicense(cert_, trust_, deviceId_);
        if (verified.accepted) {
            settings_.setValue(QStringLiteral("license/cert"), cert_);
            settings_.setValue(QStringLiteral("license/trust"), trust_);
        }
        result_ = verified;
        emit changed();
    }

signals:
    void changed();

private:
    void refresh()
    {
        const auto verified = verifyDevelopmentLicense(cert_, trust_, deviceId_);
        if (verified.accepted != result_.accepted || verified.message != result_.message) {
            result_ = verified;
            emit changed();
        }
    }

    QString deviceId_;
    QSettings settings_;
    QString cert_;
    QString trust_;
    LicenseResult result_{false, {}};
    QTimer timer_;
};

int main(int argc, char *argv[])
{
    const bool headless = std::any_of(argv + 1, argv + argc, [](const char *arg) {
        const QByteArrayView option(arg);
        return option == "--device-id" || option == "--verify-license" || option == "--parse-adb" ||
               option == "--import-profile" || option == "--help" || option == "--version";
    });
    std::unique_ptr<QCoreApplication> instance;
    if (headless) instance = std::make_unique<QCoreApplication>(argc, argv);
    else instance = std::make_unique<QGuiApplication>(argc, argv);
    QCoreApplication &app = *instance;
    QCoreApplication::setOrganizationName(QStringLiteral("Corp MobiCore"));
    QCoreApplication::setApplicationName(QStringLiteral("MobiCore Recovery"));
    QCoreApplication::setApplicationVersion(QStringLiteral("0.2.0"));
    QCommandLineParser parser;
    parser.addHelpOption();
    parser.addVersionOption();
    parser.addOptions({{QStringLiteral("data-dir"), QStringLiteral("Directorio local de la reconstrucción"), QStringLiteral("path")},
                       {QStringLiteral("device-id"), QStringLiteral("Muestra el identificador de desarrollo")},
                       {QStringLiteral("verify-license"), QStringLiteral("Comprueba el certificado offline")},
                       {QStringLiteral("cert"), QStringLiteral("Certificado de desarrollo"), QStringLiteral("path")},
                       {QStringLiteral("trust"), QStringLiteral("Clave pública Ed25519 de confianza"), QStringLiteral("path")},
                       {QStringLiteral("parse-adb"), QStringLiteral("Interpreta una salida ADB desde archivo"), QStringLiteral("path")},
                       {QStringLiteral("import-profile"), QStringLiteral("Importa un perfil JSON en el directorio local"), QStringLiteral("path")},
                       {QStringLiteral("smoke"), QStringLiteral("Carga la interfaz y sale automáticamente")},
                       {QStringLiteral("capture"), QStringLiteral("Guarda una captura durante --smoke"), QStringLiteral("path")}});
    parser.process(app);
    QTextStream output(stdout);
    if (parser.isSet(QStringLiteral("device-id"))) {
        const QString id = developmentDeviceId();
        output << id << Qt::endl;
        return id.isEmpty() ? 2 : 0;
    }
    if (parser.isSet(QStringLiteral("parse-adb"))) {
        QFile file(parser.value(QStringLiteral("parse-adb")));
        if (!file.open(QIODevice::ReadOnly) || file.size() > 65536) return 2;
        output << QJsonDocument(QJsonArray::fromVariantList(DeviceSessions::parseAdbDevices(file.readAll())))
                      .toJson(QJsonDocument::Compact) << Qt::endl;
        return 0;
    }

    const auto requested = parser.value(QStringLiteral("data-dir"));
    const QString local = qEnvironmentVariable("LOCALAPPDATA");
    const QString defaultDirectory = local.isEmpty() ? QStandardPaths::writableLocation(QStandardPaths::AppLocalDataLocation) :
        QDir(local).filePath(QStringLiteral("MobiCoreRecoveryDev/workstation"));
    const QDir directory(requested.isEmpty() ? defaultDirectory : requested);
    if (!QDir().mkpath(directory.absolutePath())) return 2;
    DevAccess access(directory);
    if (parser.isSet(QStringLiteral("cert")) || parser.isSet(QStringLiteral("trust")))
        access.activate(parser.value(QStringLiteral("cert")), parser.value(QStringLiteral("trust")));
    if (parser.isSet(QStringLiteral("verify-license"))) {
        output << access.message() << Qt::endl;
        return access.granted() ? 0 : 3;
    }
    ProfileStore profiles(directory.filePath(QStringLiteral("profiles-v1.json")));
    if (parser.isSet(QStringLiteral("import-profile"))) {
        if (!access.granted()) return 3;
        QFile file(parser.value(QStringLiteral("import-profile")));
        if (!file.open(QIODevice::ReadOnly) || file.size() > 128 * 1024) return 2;
        const auto input = QJsonDocument::fromJson(file.readAll()).object().toVariantMap();
        const bool saved = !profiles.saveProfile(input).isEmpty();
        output << profiles.status() << Qt::endl;
        return saved ? 0 : 2;
    }

    QQuickStyle::setStyle(QStringLiteral("Fusion"));
    const int fontId = QFontDatabase::addApplicationFont(QStringLiteral(":/mobicore/ui/fonts/BeVietnamPro-Regular.ttf"));
    QFontDatabase::addApplicationFont(QStringLiteral(":/mobicore/ui/fonts/BeVietnamPro-SemiBold.ttf"));
    const auto families = QFontDatabase::applicationFontFamilies(fontId);
    if (!families.isEmpty()) QGuiApplication::setFont(QFont(families.first(), 10));
    DeviceSessions sessions;
    QSettings toolSettings(directory.filePath(QStringLiteral("settings.ini")), QSettings::IniFormat);
    if (toolSettings.contains(QStringLiteral("tools/adb")))
        sessions.configureTools(toolSettings.value(QStringLiteral("tools/adb")).toString(),
                                toolSettings.value(QStringLiteral("tools/scrcpy")).toString(),
                                toolSettings.value(QStringLiteral("tools/iosPython")).toString());
    QObject::connect(&sessions, &DeviceSessions::toolsChanged, &sessions, [&] {
        toolSettings.setValue(QStringLiteral("tools/adb"), sessions.property("adbPath"));
        toolSettings.setValue(QStringLiteral("tools/scrcpy"), sessions.property("scrcpyPath"));
        toolSettings.setValue(QStringLiteral("tools/iosPython"), sessions.property("iosPython"));
    });
    if (!toolSettings.contains(QStringLiteral("tools/adb")) &&
        (!qEnvironmentVariableIsEmpty("MOBICORE_ANDROID_TOOLS") || !qEnvironmentVariableIsEmpty("MOBICORE_IOS_PYTHON")))
        sessions.configureTools(sessions.property("adbPath").toString(), sessions.property("scrcpyPath").toString(),
                                sessions.property("iosPython").toString());
    sessions.setAllowed(access.granted());
    QObject::connect(&access, &DevAccess::changed, &sessions, [&] { sessions.setAllowed(access.granted()); });
    QQmlApplicationEngine engine;
    engine.rootContext()->setContextProperty(QStringLiteral("devAccess"), &access);
    engine.rootContext()->setContextProperty(QStringLiteral("devices"), &sessions);
    engine.rootContext()->setContextProperty(QStringLiteral("profileStore"), &profiles);
    engine.loadFromModule(QStringLiteral("MobiCore.Recovery"), QStringLiteral("Main"));
    if (engine.rootObjects().isEmpty()) return 4;

    if (parser.isSet(QStringLiteral("smoke"))) {
        QTimer::singleShot(450, &app, [&] {
            const auto capture = parser.value(QStringLiteral("capture"));
            const auto window = qobject_cast<QQuickWindow *>(engine.rootObjects().first());
            if (!capture.isEmpty() && (!window || !window->grabWindow().save(capture))) {
                app.exit(5);
                return;
            }
            output << (access.granted() ? "qml-ready unlocked" : "qml-ready locked") << Qt::endl;
            app.quit();
        });
    }
    return app.exec();
}

#include "main.moc"
