#include "VideoCanvasResourceRelease.hpp"

namespace mobicore_recovery::desktop_evidence {

namespace {
void release(IUnknown*& resource)
{
    if (resource != nullptr) {
        resource->Release();
        resource = nullptr;
    }
}
}

void releaseVideoCanvasResources(VideoCanvasResourceSlots& state)
{
    // 0x141a965c0, followed by its subroutines at 0x141a96160 and 0x141a96490.
    release(state.atF0);
    release(state.atE8);
    state.at120 = 0;
    state.atF8 = 0;

    release(state.atC0);
    release(state.atB0);
    state.atD8 = 0;
    state.atD0 = 0;
    release(state.atC8);
    release(state.atB8);
    state.atDC = 0;
    state.atD4 = 0;

    for (auto it = state.at60ThroughA0.rbegin(); it != state.at60ThroughA0.rend(); ++it) {
        release(*it);
    }
    state.atA8 = 0;
    state.at58 = 0;
    state.at50 = 0;
}

}
