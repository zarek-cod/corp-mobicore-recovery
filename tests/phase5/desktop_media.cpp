#include "../../recovered-source/phase5-cpp/DesktopMedia.hpp"

#include <mfapi.h>

using namespace mobicore_recovery::desktop_evidence;

int main()
{
    const CaptureFormat capture = wasapiCaptureFormat();
    const WAVEFORMATEX& wave = capture.format;
    if (wave.wFormatTag != WAVE_FORMAT_PCM || wave.nChannels != 1 || wave.nSamplesPerSec != 48'000 ||
        wave.nAvgBytesPerSec != 96'000 || wave.nBlockAlign != 2 || wave.wBitsPerSample != 16 || wave.cbSize != 0) {
        return 1;
    }
    if (capture.shareMode != AUDCLNT_SHAREMODE_SHARED || capture.streamFlags != 0x88040000) {
        return 2;
    }
    if (!IsEqualGUID(videoInputSubtype("hevc"), MFVideoFormat_HEVC) ||
        !IsEqualGUID(videoInputSubtype("h265"), MFVideoFormat_HEVC) ||
        !IsEqualGUID(videoInputSubtype("HEVC"), MFVideoFormat_H264) ||
        !IsEqualGUID(videoInputSubtype("h264"), MFVideoFormat_H264)) {
        return 3;
    }
}
