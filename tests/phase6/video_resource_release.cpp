#include "../../recovered-source/phase6-cpp/VideoCanvasResourceRelease.hpp"

#include <cstdlib>
#include <vector>

using mobicore_recovery::desktop_evidence::releaseVideoCanvasResources;
using mobicore_recovery::desktop_evidence::VideoCanvasResourceSlots;

class Resource final : public IUnknown {
public:
    Resource(std::vector<int>& released, int identity) : released_(released), identity_(identity) {}

    HRESULT STDMETHODCALLTYPE QueryInterface(REFIID, void**) override { return E_NOINTERFACE; }
    ULONG STDMETHODCALLTYPE AddRef() override { return 1; }
    ULONG STDMETHODCALLTYPE Release() override
    {
        released_.push_back(identity_);
        return 0;
    }

private:
    std::vector<int>& released_;
    int identity_;
};

int main()
{
    std::vector<int> released;
    Resource first(released, 0xf0), second(released, 0xe8), pool(released, 0xc0),
        otherPool(released, 0xb8), lastView(released, 0xa0), firstView(released, 0x60);
    VideoCanvasResourceSlots state;
    state.atF0 = &first;
    state.atE8 = &second;
    state.atC0 = &pool;
    state.atB8 = &otherPool;
    state.at60ThroughA0.front() = &firstView;
    state.at60ThroughA0.back() = &lastView;
    state.at120 = state.atF8 = state.atDC = state.at58 = state.at50 = 123;
    state.atD8 = state.atD4 = state.atD0 = state.atA8 = 45;

    releaseVideoCanvasResources(state);
    if (state.atF0 || state.atE8 || state.atC0 || state.atB8 || state.at120 || state.atF8 ||
        state.atDC || state.at58 || state.at50 || state.atD8 || state.atD4 || state.atD0 || state.atA8 ||
        state.at60ThroughA0 != std::array<IUnknown*, 9>{}) {
        return EXIT_FAILURE;
    }
    releaseVideoCanvasResources(state);
    return released == std::vector<int>{0xf0, 0xe8, 0xc0, 0xb8, 0xa0, 0x60}
        ? EXIT_SUCCESS : EXIT_FAILURE;
}
