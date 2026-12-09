#include "DesktopMedia.hpp"

#include <mfapi.h>

namespace mobicore_recovery::desktop_evidence {

// WAVEFORMATEX and flags passed to Initialize by the original capture path at 0x141b4b920.
CaptureFormat wasapiCaptureFormat()
{
    return {{WAVE_FORMAT_PCM, 1, 48'000, 96'000, 2, 16, 0}, AUDCLNT_SHAREMODE_SHARED,
            AUDCLNT_STREAMFLAGS_AUTOCONVERTPCM | AUDCLNT_STREAMFLAGS_SRC_DEFAULT_QUALITY |
            AUDCLNT_STREAMFLAGS_EVENTCALLBACK};
}

// Input media-subtype branch in the original Media Foundation setup at 0x141b145d0.
GUID videoInputSubtype(std::string_view codec)
{
    return codec == "hevc" || codec == "h265" ? MFVideoFormat_HEVC : MFVideoFormat_H264;
}

}
