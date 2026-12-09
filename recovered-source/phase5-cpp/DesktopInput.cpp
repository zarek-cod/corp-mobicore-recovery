#include "DesktopInput.hpp"

#include <algorithm>

namespace mobicore_recovery::desktop_evidence {
namespace {

// The original rounds the unit coordinate to float before multiplying by the frame extent.
int frameCoordinate(double value, double origin, double span, std::uint16_t extent)
{
    const float unit = std::clamp(static_cast<float>((value - origin) / span), 0.0f, 1.0f);
    return std::min(static_cast<int>(unit * static_cast<float>(extent)), std::max(0, extent - 1));
}

int direction(int delta)
{
    return (delta > 0) - (delta < 0);
}

int absoluteCoordinate(std::uint16_t position, int extent)
{
    const int maximum = extent > 0 ? extent - 1 : 0;
    return static_cast<int>(maximum * (static_cast<double>(position) / 65535.0));
}

}

// Coordinate conversion within the accepted press branch at 0x141926fd0.
std::optional<CanvasPixel> canvasPressPixel(CanvasRect rect, double x, double y,
    int frameWidth, int frameHeight)
{
    if (!(rect.width > 0 && rect.height > 0 && x >= rect.left && x <= rect.left + rect.width
            && y >= rect.top && y <= rect.top + rect.height)) {
        return std::nullopt;
    }

    const auto width = static_cast<std::uint16_t>(frameWidth == 0 ? 1080 : frameWidth);
    const auto height = static_cast<std::uint16_t>(frameHeight == 0 ? 2400 : frameHeight);
    return CanvasPixel{{frameCoordinate(x, rect.left, rect.width, width),
                        frameCoordinate(y, rect.top, rect.height, height)}, width, height};
}

// Value preparation in 0x141a94450, before the original callback dispatch.
std::optional<CanvasWheel> canvasWheelSample(CanvasRect rect, double x, double y,
    int frameWidth, int frameHeight, bool hasFrame, bool cursorLocked, int firstDelta, int secondDelta)
{
    if (!hasFrame || cursorLocked || (firstDelta == 0 && secondDelta == 0)) {
        return std::nullopt;
    }
    auto pixel = canvasPressPixel(rect, x, y, frameWidth, frameHeight);
    if (!pixel) {
        return std::nullopt;
    }
    return CanvasWheel{*pixel, direction(firstDelta), -direction(secondDelta)};
}

// The original keeps the previous absolute sample separately for each RAWINPUT device.
AbsoluteMouseSample rawAbsoluteMouse(std::uint16_t normalizedX, std::uint16_t normalizedY,
    int desktopWidth, int desktopHeight, std::optional<Point> previous)
{
    const Point position{absoluteCoordinate(normalizedX, desktopWidth),
                         absoluteCoordinate(normalizedY, desktopHeight)};
    Point delta{};
    if (previous) {
        const auto dx = static_cast<std::int64_t>(position.x) - previous->x;
        const auto dy = static_cast<std::int64_t>(position.y) - previous->y;
        if (dx >= -16384 && dx <= 16384 && dy >= -16384 && dy <= 16384) {
            delta = {static_cast<int>(dx), static_cast<int>(dy)};
        }
    }
    return {position, delta};
}

std::optional<char> rawAlphanumericKey(std::uint16_t virtualKey)
{
    if (virtualKey >= 0x41 && virtualKey <= 0x5a) {
        return static_cast<char>(virtualKey + 0x20);
    }
    if (virtualKey >= 0x30 && virtualKey <= 0x39) {
        return static_cast<char>(virtualKey);
    }
    if (virtualKey >= 0x60 && virtualKey <= 0x69) {
        return static_cast<char>(virtualKey - 0x30);
    }
    return std::nullopt;
}

}
