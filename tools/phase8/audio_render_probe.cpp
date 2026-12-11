// Read WASAPI render meters for an existing process on active output endpoints.
#define NOMINMAX
#include <Windows.h>
#include <Audiopolicy.h>
#include <Endpointvolume.h>
#include <Mmdeviceapi.h>
#include <wrl/client.h>

#include <algorithm>
#include <charconv>
#include <iostream>
#include <string_view>
#include <vector>

using Microsoft::WRL::ComPtr;

int sample(DWORD processId)
{
    ComPtr<IMMDeviceEnumerator> devices;
    HRESULT status = CoCreateInstance(__uuidof(MMDeviceEnumerator), nullptr, CLSCTX_INPROC_SERVER,
                                      IID_PPV_ARGS(&devices));
    ComPtr<IMMDeviceCollection> endpoints;
    if (FAILED(status) || FAILED(devices->EnumAudioEndpoints(eRender, DEVICE_STATE_ACTIVE, &endpoints))) {
        return 2;
    }

    std::vector<ComPtr<IAudioMeterInformation>> meters;
    UINT endpointCount = 0;
    endpoints->GetCount(&endpointCount);
    unsigned renderSessions = 0;
    unsigned activeSessions = 0;
    for (UINT endpoint = 0; endpoint < endpointCount; ++endpoint) {
        ComPtr<IMMDevice> device;
        ComPtr<IAudioSessionManager2> manager;
        ComPtr<IAudioSessionEnumerator> sessions;
        int sessionCount = 0;
        if (FAILED(endpoints->Item(endpoint, &device)) ||
            FAILED(device->Activate(__uuidof(IAudioSessionManager2), CLSCTX_ALL, nullptr,
                                    reinterpret_cast<void**>(manager.GetAddressOf()))) ||
            FAILED(manager->GetSessionEnumerator(&sessions)) || FAILED(sessions->GetCount(&sessionCount))) {
            continue;
        }
        for (int index = 0; index < sessionCount; ++index) {
            ComPtr<IAudioSessionControl> control;
            ComPtr<IAudioSessionControl2> identified;
            DWORD owner = 0;
            if (FAILED(sessions->GetSession(index, &control)) || FAILED(control.As(&identified)) ||
                FAILED(identified->GetProcessId(&owner)) || owner != processId) {
                continue;
            }
            ++renderSessions;
            AudioSessionState state{};
            if (SUCCEEDED(control->GetState(&state)) && state == AudioSessionStateActive) {
                ++activeSessions;
            }
            ComPtr<IAudioMeterInformation> meter;
            if (SUCCEEDED(control.As(&meter))) {
                meters.push_back(meter);
            }
        }
    }

    float maximum = 0;
    unsigned readings = 0;
    for (int pass = 0; pass < 12 && !meters.empty(); ++pass) {
        for (const auto& meter : meters) {
            float peak = 0;
            if (SUCCEEDED(meter->GetPeakValue(&peak))) {
                maximum = std::max(maximum, peak);
                ++readings;
            }
        }
        Sleep(200);
    }
    std::cout << "{\"render_sessions\":" << renderSessions << ",\"active_sessions\":" << activeSessions
              << ",\"peak_readings\":" << readings << ",\"peak_linear\":" << maximum << "}\n";
    return 0;
}

int main(int argc, char** argv)
{
    if (argc != 2) {
        return 1;
    }
    const std::string_view value(argv[1]);
    DWORD pid{};
    const auto [end, error] = std::from_chars(value.data(), value.data() + value.size(), pid);
    if (error != std::errc{} || end != value.data() + value.size() || !pid) {
        return 1;
    }
    const HRESULT status = CoInitializeEx(nullptr, COINIT_MULTITHREADED);
    if (FAILED(status)) {
        return 2;
    }
    const int result = sample(pid);
    CoUninitialize();
    return result;
}
