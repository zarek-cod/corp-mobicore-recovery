#include "../../recovered-source/phase5-cpp/DesktopInput.hpp"

#include <stdexcept>

using namespace mobicore_recovery::desktop_evidence;

void check(bool condition, const char* description)
{
    if (!condition) {
        throw std::runtime_error(description);
    }
}

int main()
{
    const CanvasRect rect{10, 20, 300, 600};
    check(canvasPressPixel(rect, 10, 20, 0, 0) == CanvasPixel{{0, 0}, 1080, 2400}, "fallback extent");
    check(canvasPressPixel(rect, 310, 620, 720, 1280) == CanvasPixel{{719, 1279}, 720, 1280}, "last pixel");
    check(canvasPressPixel(rect, 160, 320, 720, 1280) == CanvasPixel{{360, 640}, 720, 1280}, "midpoint");
    check(!canvasPressPixel(rect, 9, 20, 0, 0), "outside rectangle");
    check(!canvasPressPixel({10, 20, 0, 600}, 10, 20, 0, 0), "empty rectangle");
    check(!canvasWheelSample(rect, 10, 20, 0, 0, false, false, 1, 1), "no frame");
    check(!canvasWheelSample(rect, 10, 20, 0, 0, true, true, 1, 1), "cursor locked");
    check(!canvasWheelSample(rect, 10, 20, 0, 0, true, false, 0, 0), "zero scroll");
    check(canvasWheelSample(rect, 10, 20, 0, 0, true, false, 120, 120) ==
        CanvasWheel{{{0, 0}, 1080, 2400}, 1, -1}, "scroll signs");
    check(canvasWheelSample(rect, 10, 20, 0, 0, true, false, -120, -120) ==
        CanvasWheel{{{0, 0}, 1080, 2400}, -1, 1}, "negative scroll signs");

    check(rawAbsoluteMouse(65535, 65535, 1920, 1080, std::nullopt) ==
        AbsoluteMouseSample{{1919, 1079}, {0, 0}}, "first absolute sample");
    check(rawAbsoluteMouse(65535, 65535, 1920, 1080, Point{1800, 1000}) ==
        AbsoluteMouseSample{{1919, 1079}, {119, 79}}, "absolute delta");
    check(rawAbsoluteMouse(65535, 0, 16385, 1080, Point{0, 0}).delta == Point{16384, 0}, "delta limit");
    check(rawAbsoluteMouse(65535, 65535, 16386, 1080, Point{0, 0}).delta == Point{0, 0}, "reject jump");
    check(rawAlphanumericKey(0x5a) == 'z', "letter normalization");
    check(rawAlphanumericKey(0x39) == '9' && rawAlphanumericKey(0x69) == '9', "numeric key parity");
    check(!rawAlphanumericKey(0x10), "modifier uses a separate path");
}
