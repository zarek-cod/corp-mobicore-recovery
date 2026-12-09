#pragma once

#include <array>
#include <cstdint>
#include <unknwn.h>

namespace mobicore_recovery::desktop_evidence {

// Offsets identify the recovered fields. This type is independent of the PE layout.
struct VideoCanvasResourceSlots {
    std::array<IUnknown*, 9> at60ThroughA0{};
    IUnknown* atB0{};
    IUnknown* atB8{};
    IUnknown* atC0{};
    IUnknown* atC8{};
    IUnknown* atE8{};
    IUnknown* atF0{};
    std::uint16_t atA8{};
    std::uint32_t atD0{};
    std::uint32_t atD4{};
    std::uint32_t atD8{};
    std::uint64_t atDC{};
    std::uint64_t atF8{};
    std::uint64_t at120{};
    std::uint64_t at50{};
    std::uint64_t at58{};
};

void releaseVideoCanvasResources(VideoCanvasResourceSlots& state);

}
