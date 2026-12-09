#pragma once

#include <Windows.h>
#include <audioclient.h>

#include <string_view>

namespace mobicore_recovery::desktop_evidence {

struct CaptureFormat {
    WAVEFORMATEX format;
    AUDCLNT_SHAREMODE shareMode;
    DWORD streamFlags;
};

CaptureFormat wasapiCaptureFormat();
GUID videoInputSubtype(std::string_view codec);

}
