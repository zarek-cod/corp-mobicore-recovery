#include "../desktop/devices/DeviceSessions.h"

#include <QFile>
#include <QTemporaryDir>
#include <QtTest>

class AndroidSessionTest final : public QObject {
    Q_OBJECT
private slots:
    void onlyControlsAuthorizedActiveSession()
    {
        QTemporaryDir output;
        QVERIFY(output.isValid());
        const auto logPath = output.filePath(QStringLiteral("invocations.txt"));
        qputenv("MOBICORE_TEST_LOG", QFile::encodeName(logPath));
        const auto tool = qEnvironmentVariable("MOBICORE_TEST_TOOL");
        QVERIFY(QFile::exists(tool));
        DeviceSessions sessions;
        sessions.configureTools(tool, tool, {});
        sessions.scanAndroid();
        QCOMPARE(sessions.androidDevices().size(), 0);
        sessions.setAllowed(true);
        sessions.scanAndroid();
        QTRY_COMPARE_WITH_TIMEOUT(sessions.androidDevices().size(), 2, 2500);
        sessions.startAndroid(QStringLiteral("fixture-blocked"), true, 1600);
        QVERIFY(!sessions.streaming());
        sessions.startAndroid(QStringLiteral("fixture-device"), false, 1280);
        QTRY_VERIFY_WITH_TIMEOUT(QFile::exists(logPath), 2500);
        sessions.tap(QStringLiteral("fixture-blocked"), 10, 10);
        sessions.tap(QStringLiteral("fixture-device"), 23, 41);
        auto invocations = [&] {
            QFile file(logPath);
            if (!file.open(QIODevice::ReadOnly)) return QByteArray();
            return file.readAll();
        };
        QTRY_VERIFY_WITH_TIMEOUT(invocations().contains("-s fixture-device shell input tap 23 41"), 2500);
        QVERIFY(invocations().contains("--serial fixture-device --max-size 1280"));
        QVERIFY(invocations().contains("--no-audio"));
        QVERIFY(!invocations().contains("fixture-blocked"));
        sessions.setAllowed(false);
        QTRY_VERIFY_WITH_TIMEOUT(!sessions.streaming(), 2500);
    }
};

QTEST_GUILESS_MAIN(AndroidSessionTest)
#include "AndroidSessionTest.moc"
