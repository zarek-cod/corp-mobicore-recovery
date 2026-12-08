#include "DevLicense.h"

#include <QByteArray>
#include <QCoreApplication>
#include <QCryptographicHash>
#include <QDateTime>
#include <QDir>
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>
#include <QLibrary>
#include <QSysInfo>
#include <memory>

namespace {
QByteArray boundedRead(const QString &path, qint64 maximum)
{
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly) || file.size() > maximum)
        return {};
    return file.read(maximum + 1);
}

QByteArray decodeField(const QJsonValue &field)
{
    if (!field.isString())
        return {};
    const QByteArray encoded = field.toString().toLatin1();
    auto result = QByteArray::fromBase64Encoding(encoded, QByteArray::Base64UrlEncoding |
        QByteArray::AbortOnBase64DecodingErrors);
    if (!result || result.decoded.toBase64(QByteArray::Base64UrlEncoding | QByteArray::OmitTrailingEquals) != encoded)
        return {};
    return result.decoded;
}

struct EvpKey;
struct EvpContext;
using InitializeKey = EvpKey *(*)(void *, const char *, const char *, const unsigned char *, size_t);
using FreeKey = void (*)(EvpKey *);
using InitializeContext = EvpContext *(*)();
using FreeContext = void (*)(EvpContext *);
using VerifyInit = int (*)(EvpContext *, void **, const void *, void *, EvpKey *);
using Verify = int (*)(EvpContext *, const unsigned char *, size_t, const unsigned char *, size_t);

const unsigned char *bytes(const QByteArray &input)
{
    return reinterpret_cast<const unsigned char *>(input.constData());
}

LicenseResult checkSignature(const QByteArray &keyBytes, const QByteArray &payload, const QByteArray &signature)
{
    // Resolve only the explicit app-local runtime to avoid loading from the working directory.
    QLibrary crypto(QDir(QCoreApplication::applicationDirPath()).filePath(QStringLiteral("libcrypto-3-x64.dll")));
    const auto createKey = reinterpret_cast<InitializeKey>(crypto.resolve("EVP_PKEY_new_raw_public_key_ex"));
    const auto freeKey = reinterpret_cast<FreeKey>(crypto.resolve("EVP_PKEY_free"));
    const auto createContext = reinterpret_cast<InitializeContext>(crypto.resolve("EVP_MD_CTX_new"));
    const auto freeContext = reinterpret_cast<FreeContext>(crypto.resolve("EVP_MD_CTX_free"));
    const auto verifyInit = reinterpret_cast<VerifyInit>(crypto.resolve("EVP_DigestVerifyInit"));
    const auto verify = reinterpret_cast<Verify>(crypto.resolve("EVP_DigestVerify"));
    if (!createKey || !freeKey || !createContext || !freeContext || !verifyInit || !verify)
        return {false, QStringLiteral("OpenSSL 3 no está disponible en la carpeta del ejecutable.")};

    const std::unique_ptr<EvpKey, FreeKey> key(createKey(nullptr, "ED25519", nullptr, bytes(keyBytes),
        size_t(keyBytes.size())), freeKey);
    const std::unique_ptr<EvpContext, FreeContext> context(createContext(), freeContext);
    if (!key || !context || verifyInit(context.get(), nullptr, nullptr, nullptr, key.get()) != 1 ||
        verify(context.get(), bytes(signature), size_t(signature.size()), bytes(payload), size_t(payload.size())) != 1)
        return {false, QStringLiteral("La firma del certificado de desarrollo no es válida.")};
    return {true, {}};
}
}

QString developmentDeviceId()
{
    const QByteArray machine = QSysInfo::machineUniqueId().trimmed().toLower();
    if (machine.isEmpty())
        return {};
    return QString::fromLatin1(QCryptographicHash::hash("mobicore-recovery/device/v1:" + machine,
                                                       QCryptographicHash::Sha256).toHex());
}

LicenseResult verifyDevelopmentLicense(const QString &certificatePath, const QString &publicKeyPath,
                                        const QString &deviceId)
{
    const QByteArray certificate = boundedRead(certificatePath, 8192);
    const QByteArray key = boundedRead(publicKeyPath, 32);
    if (deviceId.isEmpty() || key.size() != 32 || certificate.isEmpty() || certificate.size() > 8192)
        return {false, QStringLiteral("Importa un certificado de desarrollo y su clave pública de confianza.")};

    const QJsonObject envelope = QJsonDocument::fromJson(certificate).object();
    const QByteArray payload = decodeField(envelope.value(QStringLiteral("payload")));
    const QByteArray signature = decodeField(envelope.value(QStringLiteral("signature")));
    if (envelope.size() != 2 || payload.isEmpty() || signature.size() != 64)
        return {false, QStringLiteral("El certificado de desarrollo tiene un formato incorrecto.")};

    const LicenseResult checked = checkSignature(key, payload, signature);
    if (!checked.accepted)
        return checked;

    const QJsonObject claims = QJsonDocument::fromJson(payload).object();
    if (claims.size() != 4 || claims.value(QStringLiteral("aud")).toString() != QStringLiteral("mobicore-recovery-dev/v1") ||
        claims.value(QStringLiteral("device")).toString() != deviceId)
        return {false, QStringLiteral("El certificado pertenece a otro producto o equipo.")};

    const auto notBefore = claims.value(QStringLiteral("nbf")).toInteger(-1);
    const auto expires = claims.value(QStringLiteral("exp")).toInteger(-1);
    const qint64 now = QDateTime::currentSecsSinceEpoch();
    if (notBefore < 0 || notBefore > now || expires <= now || expires <= notBefore)
        return {false, QStringLiteral("El certificado aún no está vigente o ya caducó.")};
    return {true, QStringLiteral("Acceso de desarrollo verificado sin conexión.")};
}
